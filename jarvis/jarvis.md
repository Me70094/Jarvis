Stages of transmition
Analog Audio input ==> recorder.py ==> bridge.py ==> delevery.py ==> ollama ==> output.py ==> Audio output (Jarvis speaks)
Here are the python packages you need to install:
asyncio
subprocess
sys
pathlib
Path
os lameenc
soundfile
sounddevice
subprocess
shutil
time
json
wave
urllib.request
urllib.error
webbrowser
urllib.parse
http.server
whisper


Heres the command to install all packages in Windows and Linux:
First open the Folder Voice in jarvis then type in the terminal:
Windows:
python -m pip install -r requirements-windows.txt
Linux:
python -m pip install -r requirements-linux.txt

this takes the required packages and installs it on you PC

Next you need ollama first install olla running:
Windows:
winget install --id Ollama.Ollama -e
Linux:
curl -fsSL https://ollama.com/install.sh | sh

If you have installed ollama succsessfully install qwen3.5:4b:
ollama pull qwen3.5:4b

You can use other models but the model type is hard coded in the delivery.py file
If you still want to use a other model install the Model, run "ollama list" open the delivery.py 
file in jarvis/voice/delivery.py and edit in line 10 MODEL = "qwen3.5:4b" to the model you want
to use.

after that you should be ready to go, open the file "Jarvis - Verknüpfung.Ink" to start it on windows
Linux: 
you need to open the file start.sh its in the folder jarvis there type in the command:
chmod +x start.sh

than execute that file using:
./start.sh

if you read till here you will handle jarvis like a pro and can contact me if you have 
anyproblems please use the code word "Jarvis Banana Failure" so i know you read this .md file
and really have a real problem.

thanks for the download!
