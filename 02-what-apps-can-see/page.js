// The same thirty things, asked by a web page. Paste this into the console of any https page (made for Chrome).
// Eleven of the thirty have a browser call to try. The other nineteen (serial number, installed apps, listening ports...)
// have no direct call. Indirect tricks exist and are not tried here.
// Only answered or not is kept, never the value. Nothing is sent anywhere.
(async () => {
  const answered = {};
  const ask = async (what, call) => {
    try { const v = await call(); answered[what] = v !== undefined && v !== null && v !== "" && v !== false; }
    catch { answered[what] = false; }
  };
  const hint = async (name) => (await navigator.userAgentData.getHighEntropyValues([name]))[name];

  await ask("core count", () => navigator.hardwareConcurrency);
  await ask("memory size", () => navigator.deviceMemory);            // rounded by the browser
  await ask("processor", () => hint("architecture"));                // "arm" or "x86"; the graphics chip often names the rest
  await ask("model", () => hint("model"));                           // empty on a computer
  await ask("system version", () => hint("platformVersion"));
  await ask("language and region", () => navigator.language);
  await ask("time zone", () => Intl.DateTimeFormat().resolvedOptions().timeZone);
  await ask("battery state", async () => Number.isFinite((await navigator.getBattery()).level));   // a desktop says "full"
  await ask("graphics chip", () => {
    const gl = document.createElement("canvas").getContext("webgl");
    return gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL);
  });
  await ask("local IP address", async () => {                        // Chrome answers with a random .local name instead
    const peer = new RTCPeerConnection({ iceServers: [] }), found = [];
    peer.createDataChannel("x");
    peer.onicecandidate = (e) => e.candidate && found.push(e.candidate.candidate);
    await peer.setLocalDescription(await peer.createOffer());
    await new Promise((done) => setTimeout(done, 1500));
    peer.close();
    return found.some((c) => /\b(10|192\.168|172\.(1[6-9]|2\d|3[01]))\.\d+/.test(c));
  });
  await ask("seconds since last key or mouse", async () =>           // needs a permission
    "IdleDetector" in window && (await navigator.permissions.query({ name: "idle-detection" })).state === "granted");

  console.table(answered);
  const result = `${Object.values(answered).filter(Boolean).length} of 30`;
  console.log(result);
  return result;
})();
