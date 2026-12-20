# Agentic persistent Memory and the impact on temporal awareness.

I was reading a book about AGI [Considerations on the AI Endgame](https://www.routledge.com/Considerations-on-the-AI-Endgame-Ethics-Risks-and-Computational-Frameworks/Ziesche-Yampolskiy/p/book/9781032933832) and the concept of qualia. I thought it might be interesting to give persistent memory to agents and let them discuss.  Interestingly this is now commonplace in most of the agents we use nowadays.  

I let the experiment run for several days with my 3060 12Gb card whirring away.  As I had the ability to interject into their conversations I tested temporal awareness and interestingly for most of the models without the context of the sqllite database storing long term memory they claimed they did not, but with a day or so of interactions they changed their minds.  

You'll need to install ollama https://ollama.com/download and download some local or use cloud models.  I'd used local models only for this.

```
pip install ollama
pip install chromadb
pip install tokenization
pip install tokenizer
pip install --upgrade nltk
python -m nltk.downloader popular
pip install keras
pip uninstall -y tokenizers
pip install --no-cache-dir "tokenizers>=0.19.0,<0.22.0"

```
If running on a laptop maybe go for something like llama3.1:8b if running on a laptop.

<img width="1305" height="896" alt="Agents Chatting" src="https://github.com/user-attachments/assets/af0a4c02-522c-466c-89d0-3591f75cb80e" />
