import ollama
from memory import Memory

class ChatAgent:
    def __init__(self, name, model_name, system_prompt, memory: Memory, **kwargs):
        self.name = name
        self.model_name = model_name
        self.system_prompt = system_prompt
        self.memory = memory
        self.history = []
        self.options = kwargs

    def is_repetitive(self, conversation_history, threshold=0.8):
        """
        Check if the conversation is repetitive based on recent history.
        We check if the last few messages from the SAME sender are very similar.
        """
        # Get last few messages
        last_few = conversation_history[-6:] # Check last 6 turns (3 from each)
        if len(last_few) < 4:
            return False
            
        # Extract messages from this agent and the other agent
        my_msgs = [m['message'] for m in last_few if m['sender'] == self.name]
        other_msgs = [m['message'] for m in last_few if m['sender'] != self.name]
        
        from difflib import SequenceMatcher
        
        # Check for repetition in my own messages
        if len(my_msgs) >= 2:
            similarity = SequenceMatcher(None, my_msgs[-1], my_msgs[-2]).ratio()
            if similarity > threshold:
                return True
                
        # Check for repetition in other's messages (looping)
        if len(other_msgs) >= 2:
            similarity = SequenceMatcher(None, other_msgs[-1], other_msgs[-2]).ratio()
            if similarity > threshold:
                return True
                
        return False

    def respond(self, other_agent_message, conversation_history, repetition_threshold=0.9, n_memories=3):
        """
        Generate a response based on the other agent's message and history.
        
        Args:
            other_agent_message (str): The last message from the other agent.
            conversation_history (list): The full conversation history so far.
            repetition_threshold (float): Threshold for detecting loops.
            n_memories (int): Number of relevant memories to retrieve (plus N/2 random).
        """
        
        # 0. Check for "Change Subject" signal from other agent
        change_subject_request = False
        if "propose new options" in other_agent_message.lower() or "change the subject" in other_agent_message.lower():
            change_subject_request = True
            
        # 1. Check for repetition (if not already changing subject)
        is_stuck = False
        if not change_subject_request:
            is_stuck = self.is_repetitive(conversation_history, threshold=repetition_threshold)

        # 2. Retrieve relevant past memories based on the current context (input message)
        retrieved_docs = self.memory.retrieve_memory(other_agent_message, n_results=n_memories)
        context_str = "\n".join(retrieved_docs) if retrieved_docs else "No relevant past memories."
        
        # 3. Construct the full prompt
        
        system_instructions = self.system_prompt
        
        # Inject specific instructions based on state
        if change_subject_request:
            system_instructions += "\n\nCRITICAL INSTRUCTION: The other agent has requested to change the subject. You MUST propose exactly three distinct, new topics for discussion based on your personality. Format them as a numbered list."
        elif is_stuck:
            system_instructions += "\n\nCRITICAL INSTRUCTION: The conversation is becoming repetitive. You MUST ask to change the subject. Do not continue the current topic. Say something like 'We are going in circles, let's change the subject.'"
        
        messages = [
            {'role': 'system', 'content': f"{system_instructions}\n\nRunning Context (Long-term Memory):\n(Format: [Timestamp] Memory Content)\n{context_str}"}
        ]
        
        for turn in conversation_history[-10:]: # Look at last 10 turns
             role = 'assistant' if turn['sender'] == self.name else 'user'
             messages.append({'role': role, 'content': turn['message']})
        
        if not conversation_history or conversation_history[-1]['message'] != other_agent_message:
             messages.append({'role': 'user', 'content': other_agent_message})

        # 4. Call Ollama with options (temperature, etc)
        response = ollama.chat(model=self.model_name, messages=messages, options=self.options)
        content = response['message']['content']
           
        # 5. Save this interaction to memory (Long-term storage)
        interaction = f"Other: {other_agent_message}\nMe ({self.name}): {content}"
        self.memory.add_memory(
            agent_name=self.name, 
            content=interaction, 
            metadata={"type": "conversation_turn"}
        )
        
        return content
