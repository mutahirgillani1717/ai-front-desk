// Adds a floating chat button to any website.
// Use: <script src="https://YOUR-SERVER/widget.js"></script>
(() => {
  const server = new URL(document.currentScript.src).origin;
  const frame = document.createElement("iframe");
  frame.src = server + "/";
  frame.title = "Chat assistant";
  frame.style.cssText = "display:none;position:fixed;right:16px;bottom:84px;width:min(400px,92vw);" +
    "height:min(620px,75vh);border:0;border-radius:18px;box-shadow:0 10px 40px #0004;z-index:99999";

  const button = document.createElement("button");
  button.textContent = "Chat with us";
  button.style.cssText = "position:fixed;right:16px;bottom:20px;background:#0f4c81;color:#fff;" +
    "border:0;border-radius:30px;padding:14px 22px;cursor:pointer;z-index:99999";
  button.onclick = () => {
    frame.style.display = frame.style.display === "none" ? "block" : "none";
  };
  document.body.append(frame, button);
})();
