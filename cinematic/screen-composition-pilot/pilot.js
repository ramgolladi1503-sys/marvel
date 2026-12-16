const frame = document.querySelector('.frame');
const status = document.querySelector('#status');
document.querySelectorAll('[data-action]').forEach(button => {
  button.addEventListener('click', () => {
    const action = button.dataset.action;
    frame.className = 'frame';
    void frame.offsetWidth;
    if (action === 'play') {
      frame.classList.add('play');
      status.textContent = 'Playing a 2D crop study · no spatial camera';
    } else if (action === 'inspect') {
      frame.classList.add('inspect');
      status.textContent = 'Inspection crop · held source study';
    } else {
      status.textContent = 'Geometry unavailable · genuine scene model required';
    }
  });
});
