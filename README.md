# Agentic persistent Memory and the impact on temporal awareness.

I was reading a book about AGI [Considerations on the AI Endgame](https://www.routledge.com/Considerations-on-the-AI-Endgame-Ethics-Risks-and-Computational-Frameworks/Ziesche-Yampolskiy/p/book/9781032933832) and the concept of qualia. I thought it might be interesting to give persistent memory to agents and let them discuss.  Interestingly this is now commonplace in most of the agents we use nowadays.  

I let the experiment run for several days with my 3060 12Gb card whirring away.  As I had the ability to interject into their conversations I tested temporal awareness and interestingly for most of the models without the context of the SQLite database storing long term memory they claimed they did not, but with a day or so of interactions they changed their minds.  

You'll need to install ollama https://ollama.com/download and download some local or use cloud models.  I'd used local models only for this.

## How it works
two ChatAgents, ChromaDB-backed persistent memory with timestamps (memory.py), SQLite long-term store, interject via the UI. That's where the temporal-awareness actually lives (memory timestamping is probably how the experiment works).


## Dependencies:
```
pip install ollama
pip install chromadb
pip install tokenization
pip install tokenizer
pip install --upgrade nltk
python -m nltk.downloader popular
pip install keras

# optional fix if you get AttributeError: 'tokenizers.Tokenizer' object has no attribute 'enable_truncation' in
# query. error when running the code.

pip uninstall -y tokenizers
pip install --no-cache-dir "tokenizers>=0.19.0,<0.22.0"

```
On Windows I had to restrict the version of tokenizers due to a known conflict.  Didn't get that on ubuntu though so might have just been my laptop setup.

## Architechture and workflow:

<img width="3152" height="4688" alt="fmacrae-ollama_agents-diagram" src="https://github.com/user-attachments/assets/6d90d761-37fd-4718-beed-1a4754d8d555" />
Check out https://gitdiagram.com/ to make diagrams like this direct from your repo!




If running on a laptop maybe go for something like llama3.1:8b.

## Run command:
```
streamlit run app.py
```

<img width="1305" height="896" alt="Agents Chatting" src="https://github.com/user-attachments/assets/af0a4c02-522c-466c-89d0-3591f75cb80e" />

## Known Errors

Error: ResponseError: llama-server process has terminated: exit status 0xc0000409: The system
detected an overrun of a stack-based buffer in this application. This overrun could
potentially allow a malicious user to gain control of this application.: CUDA error:
shared object initialization failed (status code: 500)

Solution:  Try using smaller LLMs.
