// Mobile Navigation & Drawer Toggle
document.addEventListener('DOMContentLoaded', function() {
  const sidebar = document.querySelector('.sidebar');
  if (!sidebar) return;

  // 1. Create Topbar for mobile
  const topbar = document.createElement('div');
  topbar.className = 'mobile-topbar';

  // Extract dashboard title
  const sidebarTitle = sidebar.querySelector('h2');
  const titleText = sidebarTitle ? sidebarTitle.innerText.trim() : 'Dashboard';

  topbar.innerHTML = `
    <div class="mobile-topbar-left">
      <button class="mobile-hamburger-btn" aria-label="Open Navigation">
        <span></span>
        <span></span>
        <span></span>
      </button>
      <span class="mobile-topbar-title">${titleText}</span>
    </div>
    <span class="mobile-topbar-badge">Menu ☰</span>
  `;

  // 2. Create Backdrop Overlay
  const overlay = document.createElement('div');
  overlay.className = 'mobile-overlay';

  // 3. Add Close Button inside sidebar header
  if (sidebarTitle && !sidebar.querySelector('.mobile-close-btn')) {
    const closeBtn = document.createElement('button');
    closeBtn.className = 'mobile-close-btn';
    closeBtn.innerHTML = '&times;';
    closeBtn.setAttribute('aria-label', 'Close Navigation');
    closeBtn.onclick = closeDrawer;
    sidebarTitle.appendChild(closeBtn);
  }

  // Insert before body's first element
  document.body.insertAdjacentElement('afterbegin', overlay);
  document.body.insertAdjacentElement('afterbegin', topbar);

  // Toggle handlers
  const hamburger = topbar.querySelector('.mobile-hamburger-btn');
  const badge = topbar.querySelector('.mobile-topbar-badge');

  function openDrawer() {
    sidebar.classList.add('active');
    overlay.classList.add('active');
    document.body.style.overflow = 'hidden';
  }

  function closeDrawer() {
    sidebar.classList.remove('active');
    overlay.classList.remove('active');
    document.body.style.overflow = '';
  }

  if (hamburger) hamburger.addEventListener('click', openDrawer);
  if (badge) badge.addEventListener('click', openDrawer);
  overlay.addEventListener('click', closeDrawer);

  // Close drawer when a navigation link is clicked
  const links = sidebar.querySelectorAll('a');
  links.forEach(link => {
    link.addEventListener('click', closeDrawer);
  });
});
