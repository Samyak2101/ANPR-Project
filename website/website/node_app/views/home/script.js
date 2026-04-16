var swiper = new Swiper(".swiper", {
  effect: "cube",
  grabCursor: true,
  loop: true,
  speed: 1000,
  cubeEffect: {
    shadow: false,
    slideShadows: true,
    shadowOffset: 10,
    shadowScale: 0.94,
  },
  autoplay: {
    delay: 2000,
    pauseOnMouseEnter: true,
  },
});

const searchButton = document.getElementById('search_loader');
const loginButton = document.getElementById('login_button');

searchButton.addEventListener('click', (e) => {
  e.preventDefault(); // Prevent the default link behavior

  // Check if the user is logged in
  const sessionId = getCookie('sessionId');

  if (sessionId) {
    // Redirect to the search page
    window.location.href = '/search';
  } else {
    // Redirect to the login page
    window.location.href = '/login';
  }
});

// Helper function to get a cookie value
function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop().split(';').shift();
}




// Select the grid container
const gridContainer = document.getElementById('gridContainer');

// Intersection Observer options
const options = {
  root: null, // Use the viewport as the root
  threshold: 0.5 // Trigger when at least 50% of the element is visible
};

// Callback function to handle the intersection changes
const callback = (entries, observer) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      // When the grid container comes into view, add the animation class
      entry.target.classList.add('animate');
      // Once animation starts, stop observing
      observer.unobserve(entry.target);
    }
  });
};

// Create an Intersection Observer instance with the callback function and options
const observer = new IntersectionObserver(callback, options);

// Observe the grid container
observer.observe(gridContainer);
