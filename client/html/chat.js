document.getElementById('ask').addEventListener('click', async () => {
  const reply = document.getElementById('reply');
  reply.hidden = false;
  reply.className = '';
  reply.textContent = 'Thinking...';
  const res = await fetch('/chat', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({question: document.getElementById('question').value}),
  });
  const data = await res.json();
  if (data.blocked) {
    reply.className = 'blocked';
    reply.textContent = 'Blocked by LogRite AI Warden. Please do not share card details here.';
  } else if (data.error) {
    reply.textContent = data.error;
  } else {
    reply.textContent = data.answer;
  }
});
