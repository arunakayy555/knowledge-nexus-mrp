import { spawn } from "child_process";

console.log("Starting Streamlit App...");

// Spawn the Streamlit process
// We use the full path or just 'streamlit' assuming it's in the path from the python env
const streamlit = spawn("streamlit", ["run", "app.py", "--server.port", "5000", "--server.address", "0.0.0.0"], {
  stdio: "inherit",
  shell: true
});

streamlit.on("error", (err) => {
  console.error("Failed to start Streamlit:", err);
});

streamlit.on("close", (code) => {
  console.log(`Streamlit exited with code ${code}`);
  process.exit(code ?? 0);
});

// Handle termination signals to kill the child process
process.on('SIGTERM', () => {
  streamlit.kill('SIGTERM');
  process.exit(0);
});

process.on('SIGINT', () => {
  streamlit.kill('SIGINT');
  process.exit(0);
});
