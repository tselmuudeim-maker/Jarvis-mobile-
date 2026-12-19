const $ = id => document.getElementById(id);
let pin = localStorage.getItem("jarvis_pin") || prompt("Enter your JARVIS PIN (default: 2468):") || "";
localStorage.setItem("jarvis_pin", pin);
let voiceOn = true;
const headers = {"Content-Type":"application/json","X-JARVIS-PIN":pin};
async function api(path, options={}) {
  const res = await fetch(path,{...options,headers:{...headers,...(options.headers||{})}});
  if(res.status===401){localStorage.removeItem("jarvis_pin");alert("Incorrect PIN. Refresh and try again.");throw new Error("Unauthorized");}
  if(!res.ok){const e=await res.json().catch(()=>({detail:"Request failed"}));throw new Error(e.detail||"Request failed");}
  return res.json();
}
function addMessage(text, who="system"){const el=document.createElement("div");el.className="message "+who;el.textContent=text;$("chatLog").appendChild(el);$("chatLog").scrollTop=$("chatLog").scrollHeight;}
function say(text){if(voiceOn && "speechSynthesis" in window){speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(text);u.rate=1;u.pitch=.95;speechSynthesis.speak(u);}}
async function sendMessage(text){if(!text.trim())return;addMessage(text,"user");$("messageInput").value="";try{const d=await api("/api/chat",{method:"POST",body:JSON.stringify({message:text})});addMessage(d.reply);say(d.reply);}catch(e){addMessage("Connection error: "+e.message);}}
$("chatForm").addEventListener("submit",e=>{e.preventDefault();sendMessage($("messageInput").value);});
$("speakToggle").onclick=()=>{voiceOn=!voiceOn;$("speakToggle").textContent="VOICE: "+(voiceOn?"ON":"OFF");};
$("listenBtn").onclick=()=>{
 const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(!SR){$("voiceHint").textContent="Speech recognition is not supported in this browser. Use Chrome, or type below.";return;}
 const rec=new SR();rec.lang="en-US";rec.interimResults=false;rec.maxAlternatives=1;
 $("listenBtn").textContent="◉ LISTENING...";
 rec.onresult=e=>sendMessage(e.results[0][0].transcript);
 rec.onerror=e=>$("voiceHint").textContent="Voice input issue: "+e.error+". You can still type commands.";
 rec.onend=()=>$("listenBtn").textContent="◉  START VOICE";
 rec.start();
};
async function loadTasks(){try{const d=await api("/api/tasks");$("tasks").innerHTML="";d.tasks.forEach(t=>{const row=document.createElement("div");row.className="task";const span=document.createElement("span");span.textContent=t.task;const del=document.createElement("button");del.textContent="REMOVE";del.onclick=async()=>{await api("/api/tasks/"+t.id,{method:"DELETE"});loadTasks();};row.append(span,del);$("tasks").append(row);});}catch(e){addMessage("Task list unavailable: "+e.message);}}
$("taskForm").onsubmit=async e=>{e.preventDefault();const task=$("taskInput").value.trim();if(!task)return;try{await api("/api/tasks",{method:"POST",body:JSON.stringify({task})});$("taskInput").value="";loadTasks();}catch(err){alert(err.message);}};
document.querySelectorAll("[data-app]").forEach(b=>b.onclick=async()=>{try{const d=await api("/api/open/"+b.dataset.app,{method:"POST"});addMessage(d.message);}catch(e){addMessage(e.message);}});
function tick(){$("clock").textContent=new Date().toLocaleTimeString();}setInterval(tick,1000);tick();
api("/api/status").then(()=>{$("statusText").textContent="SYSTEM ONLINE";}).catch(()=>{$("statusText").textContent="PIN REQUIRED";});
loadTasks();
