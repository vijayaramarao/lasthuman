// Run in a disposable Chromium with synthetic audio/video devices.
const {spawn}=require('node:child_process');
const cp=spawn('chromium',['--headless','--no-sandbox','--disable-gpu','--no-first-run','--remote-debugging-port=9225','--user-data-dir=/tmp/lh-test','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--allow-file-access-from-files','file:///opt/lh/call.html'],{stdio:'inherit'});
const pause=ms=>new Promise(r=>setTimeout(r,ms));
async function page(url){
 const ws=new WebSocket(url);
 await new Promise(r=>ws.onopen=r);
 let id=0;
 return async expression=>{
  ws.send(JSON.stringify({id:++id,method:'Runtime.evaluate',params:{expression,returnByValue:true}}));
  return new Promise((resolve,reject)=>ws.onmessage=event=>{
   let m=JSON.parse(event.data);
   if(m.id===id)m.result.exceptionDetails?reject(Error(m.result.exceptionDetails.text)):resolve(m.result.result.value)
  })
 }
}
async function wait(f,e){
 for(let i=0;i<80;i++){let v=await f(e);if(v)return v;await pause(200)}
 throw Error(e)
}
(async()=>{
 await pause(8500);
 await fetch('http://127.0.0.1:9225/json/new?file:///opt/lh/call.html',{method:'PUT'});await pause(1200);
 const urls=await (await fetch('http://127.0.0.1:9225/json')).json();
 const [a,b]=await Promise.all(urls.filter(u=>u.url.endsWith('call.html')).map(u=>page(u.webSocketDebuggerUrl)));
 await a('cam.checked=true;invite.click()');
 const offer=await wait(a,'out.value');
 await b('cam.checked=true;inbox.value='+JSON.stringify(offer)+';answer.click()');
 const answer=await wait(b,'out.value');
 await a('inbox.value='+JSON.stringify(answer)+';finish.click()');
 for(let f of [a,b]){
 await wait(f,'pc.connectionState==="connected" && remote.videoWidth>0');
 await wait(f,'talk.dispatchEvent(new PointerEvent("pointerdown",{pointerId:1}));stream.getAudioTracks()[0].enabled');
 await wait(f,'talk.dispatchEvent(new PointerEvent("pointerup"));!stream.getAudioTracks()[0].enabled');
 }
 await a('end.click()');
 await wait(a,'!stream&&!pc');
 console.log('Synthetic WebRTC pair: video, talk/release, hangup passed');
})().then(()=>process.exit(0),e=>{console.error(e);process.exit(1)}).finally(()=>cp.kill());
