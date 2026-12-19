"""VR95: types all ten terminal shortcuts into real interactive shells and
records what each one did. Run: python3 scripts/measure-terminal-shortcuts.py
"""
import os,pty,time,select,re,subprocess
LOG=[]
SENT=[""]
def print(*a):
    LOG.append(" ".join(str(x) for x in a)); os.write(1,(LOG[-1]+"\n").encode())
def run(cmd,setup,keys):
    """Type keys, then Enter; the shell prints the arguments it received."""
    pid,fd=pty.fork()
    if pid==0:
        os.environ.update(TERM="xterm",HISTFILE="/dev/null",PS1="$ "); os.execvp(cmd[0],cmd)
    def rd(t=0.35):
        out=b""
        end=time.time()+t
        while time.time()<end:
            if select.select([fd],[],[],0.05)[0]:
                try: out+=os.read(fd,9999)
                except OSError: break
        return out.decode(errors="replace")
    rd(0.8)
    for s in setup: os.write(fd,s.encode()+b"\r"); rd(0.25)
    SENT[0]=""
    for k in keys: os.write(fd,k.encode()); SENT[0]+=rd(0.12)
    os.write(fd,b"\r"); out=rd(0.5)
    try: os.close(fd)
    except OSError: pass
    return out
C=lambda c:chr(ord(c)-64)
show='show(){ printf "<%s>" "$*"; }'
T={
 "A then type X": ["show one two",C("A"),"show X; "],
 "E after A": ["show one",C("A"),C("E")," two"],
 "W": ["show one two three",C("W")],
 "U at end": ["show one two",C("U"),"show cleared"],
 "W then Y": ["show one two",C("W"),C("Y")],
 "W,U,Y back to back": ["show one two",C("W"),C("U"),C("Y")],
 "U then Y": ["show one two",C("U"),C("Y")],
 "R": [C("R"),"hist",],
}
for name,cmd in (("bash",["/bin/bash","--norc","--noprofile","-i"]),("zsh",["/bin/zsh","-f","-i"])):
    for n,k in T.items():
        o=run(cmd,[show,"show history line"] + (["bindkey -e"] if name=="zsh" else []),k)
        print(name,"|",n,"|",re.findall(r"<([^>%]*)>",re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",o)))
    o=run(cmd,["bindkey -e"] if name=="zsh" else [],["sleep 30\r",C("Z"),"jobs"]); print(name,"| Z |",re.findall(r"(?i)(?:suspended|stopped)[^\r\n]*",o)[:1])
    o=run(cmd,[],["sleep 30\r",C("C"),"echo code=$?"]); print(name,"| C |",re.findall(r"code=\d+",o))
    o=run(cmd,["bindkey -e"] if name=="zsh" else [],["show",C("L")]); print(name,"| L clears the screen |", "\x1b[H\x1b[2J" in SENT[0] or "\x1b[2J" in SENT[0] or "\x1b[J" in SENT[0])
    pid,fd=pty.fork()
    if pid==0: os.execvp(cmd[0],cmd)
    def drain(t):
        e=time.time()+t
        while time.time()<e:
            if select.select([fd],[],[],.05)[0]:
                try: os.read(fd,9999)
                except OSError: return
    drain(1); os.write(fd,b"\x04"); drain(1.2); time.sleep(.2)
    print(name,"| D exits the shell |",os.waitpid(pid,os.WNOHANG)[0]==pid)
print("left arrows from the end of 'gti push origin main' to the start:",len("gti push origin main"))
ver=[subprocess.run([c,"--version"],capture_output=True,text=True).stdout.split("\n")[0] for c in ("/bin/bash","/bin/zsh")]
open("curriculum/vertical/95-terminal-shortcuts/runs/shells.txt","w").write("\n".join(ver+[""]+LOG)+"\n")
