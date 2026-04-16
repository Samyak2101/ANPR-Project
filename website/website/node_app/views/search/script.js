$(".jsFilter").on("click", function() {
  $(".filter-menu").toggleClass("active");
});

// Event listener for grid and list view
$(".grid").on("click", function() {
  $(".list").removeClass("active");
  $(".grid").addClass("active");
  $(".products-area-wrapper").addClass("gridView").removeClass("tableView");
});

$(".list").on("click", function() {
  $(".list").addClass("active");
  $(".grid").removeClass("active");
  $(".products-area-wrapper").removeClass("gridView").addClass("tableView");
});

// Event listener for sidebar items
$("#sidebar-list-item-home").on("click", function() {
  window.location.replace($(this).attr("href"));
  $("#sidebar-list-item-home").addClass("active");
  $("#sidebar-list-item-Search, #sidebar-list-item-Statistics, #sidebar-list-item-About").removeClass("active");
});

$("#sidebar-list-item-Search").on("click", function() {
  window.location.replace($(this).attr("href"));
  $("#sidebar-list-item-Search").addClass("active");
  $("#sidebar-list-item-home, #sidebar-list-item-Statistics, #sidebar-list-item-About").removeClass("active");
});

$("#sidebar-list-item-Statistics").on("click", function() {
  window.location.replace($(this).attr("href"));
  $("#sidebar-list-item-Statistics").addClass("active");
  $("#sidebar-list-item-home, #sidebar-list-item-Search, #sidebar-list-item-About").removeClass("active");
});

$("#sidebar-list-item-About").on("click", function() {
  window.location.replace($(this).attr("href"));
  $("#sidebar-list-item-About").addClass("active");
  $("#sidebar-list-item-home, #sidebar-list-item-Search, #sidebar-list-item-Statistics").removeClass("active");
});

$(".mode-switch").on("click", function() {
  $("html").toggleClass("light");
  $(this).toggleClass("active");
});

// Get references to the search bar and filter dropdowns
const carColorFilter = document.querySelector('#car-color-filter');
const numberPlateFilter = document.querySelector('#number-plate-filter');
const applyFilterBtn = document.querySelector('.filter-button.apply');
const carTypeFilter = document.querySelector('#car-type-filter');
const verifiedFilter = document.querySelector('#verified-filter');
// Add event listener to the "Apply" button
function debounce(func, delay) {
  let timeoutId;
  return function(...args) {
    clearTimeout(timeoutId);
    timeoutId = setTimeout(() => {
      func.apply(this, args);
    }, delay);
  };
}
const searchBar = document.querySelector('.search-bar');
const debouncedSendRequest = debounce(() => {
  const searchTerm = searchBar.value.trim();
  const carColor = carColorFilter.value;
  const numberPlateType = numberPlateFilter.value;
  sendRequestToBackend(searchTerm);
}, 1000); // Adjust the delay (in milliseconds) as needed
searchBar.addEventListener('input', debouncedSendRequest);
applyFilterBtn.addEventListener('click', () => {
  const searchTerm = searchBar.value.trim();
  const carColor = carColorFilter.value;
  const numberPlateType = numberPlateFilter.value;
  const carTypeFilter = carTypeFilter.value;
  const verifiedFilter = verifiedFilter.value;
  sendRequestToBackend(searchTerm, carColor, numberPlateType ,carTypeFilter, verifiedFilter);
  $(".filter-menu").removeClass("active");
});

const searchResultsContainer = document.getElementById('#search-results-container');

function sendRequestToBackend(searchTerm, carColor, numberPlateType ,carTypeFilter, verifiedFilter) {
  const data = {
    searchTerm,
    carColor,
    numberPlateType,
    carTypeFilter,
    verifiedFilter
  };

    fetch('/search', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(searchResults => {
        renderSearchResults(searchResults.cars);
    })
    .catch(error => {
        console.error('Error:', error);
    });
}

function renderSearchResults(cars) {
  const productsAreaWrapper = document.querySelector('.products-area-wrapper');
  const productsHeader = productsAreaWrapper.querySelector('.products-header');

  // Clear previous search results
  while (productsAreaWrapper.lastChild !== productsHeader) {
    productsAreaWrapper.removeChild(productsAreaWrapper.lastChild);
  }

  cars.forEach(car => {
    const productRow = document.createElement('div');
    productRow.id = car._id;
    productRow.classList.add('products-row');
    productRow.innerHTML = `
      <div class="product-cell image">
        <img src="${car.car_image.base64}" alt="image">
        <span>${car.number_plate_image.license_plate_text}</span>
      </div>
      <div class="product-cell Car color"><span class="cell-label">Car color:</span>${car.car_image.color}</div>
      <div class="product-cell plate color">
        <span class="cell-label">status:</span>
        <span class="status ${car.verified ? 'active' : 'disabled'}">${car.verified ? 'Verified' : 'Unverified'}</span>
      </div>
      <div class="product-cell CameraNumber"><span class="cell-label">camera:</span>${car.camera_id}</div>
      <div class="product-cell Date"><span class="cell-label">Date:</span>${new Date(car.car_image.created_at).toLocaleDateString()}</div>
      <div class="product-cell plate color"><span class="cell-label">Number Plate Color:</span>${car.number_plate_image.color}</div>
    `;
    
    productsAreaWrapper.appendChild(productRow);
    productRow.addEventListener('click', () => {
      console.log(productRow.id);
      const productId = productRow.id;
      // Send the product ID to the backend through a POST request
      sendProductIdToBackend(productId);
      $(".transparent-modal").addClass("active");
    });
  });
}
function sendProductIdToBackend(productId) {
  fetch('/search', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ productId })
  })
  .then(response => response.json())
  .then(data => {
    if (data.error) {
      console.error('Error:', data.message);
    } else {
      const { cars } = data;
      window.globalVar = cars[0];
      window.id=productId;
      updateModalContentWithCarData(cars[0]);
    }
  })
  .catch(error => {
    console.error('Error:', error);
  });
}
function updateModalContentWithCarData(carData) {
  const $wizardCalloutBodies = $(".wizard-callout-body");
  $wizardCalloutBodies.empty();

  const dataPoints = [
    `Car Color: ${carData.car_image.color}`,
    `Number Plate Color: ${carData.number_plate_image.color}`,
    `Camera Number: ${carData.camera_id}`,
    `Verification Status: ${carData.verified ? 'Verified' : 'Unverified'}`,
    `Timestamp: ${carData.car_image.created_at ? new Date(carData.car_image.created_at).toLocaleString() : 'Invalid Date'}`
  ];

  const $modalData = $('<div>').addClass('modal-data');
  dataPoints.forEach(point => {
    const $dataPoint = $(`<p contenteditable="true">${point}</p>`);
    $modalData.append($dataPoint);
  });

  const $modalImage1 = $('<div>').addClass('modal-image');
  const imageElement1 = $(`<img src="${carData.number_plate_image.base64 || ''}" alt="Car Image" style="width: 490px; height: 100px; border-radius: 10px;">`);
  $modalImage1.append(imageElement1);

  const $modalImage2 = $('<div>').addClass('modal-image-2');
  const imageElement2 = $(`<img src="${carData.car_image.base64 || ''}" alt="Car Image" style="width: 300px; height: 160px; border-radius: 10px;">`);
  $modalImage2.append(imageElement2);
  
  const $modalImage3 = $('<div>').addClass('modal-image-3');
  const imageElement3 = $(`<img src="${carData.full_frame}" alt="Another Image" style="width: 490px; height: 240px; border-radius: 10px;">`);
  $modalImage3.append(imageElement3);

  const $imageContainer = $('<div>').addClass('image-container');
  $imageContainer.append($modalImage1, $modalImage3);

  const $full_data_container = $('<div>').addClass('full-data-container');
  $full_data_container.append($modalData, $modalImage2);

  $("#introStep1").append($full_data_container, $imageContainer);
}

const done = '<span>Done</span>';

$(document).ready(function() {
  $(".close-modal").on("click", function() {
    $(".transparent-modal").removeClass("active");
  });

  $(".back-wizard").remove(); // Remove the "Back" button
  $(".next-step").html(done); // Replace "Next" with "Done"

  $(".next-step").on("click", function() {
    const updatedData = {
      id: window.globalVar._id, // Assuming the ID is available in window.globalVar
      carData: {
        car_image: {
          color: $(".modal-data p:nth-child(1)").text().split(": ")[1],
          created_at: $(".modal-data p:nth-child(5)").text().split(": ")[1]
        },
        number_plate_image: {
          color: $(".modal-data p:nth-child(2)").text().split(": ")[1]
        },
        camera_id: $(".modal-data p:nth-child(3)").text().split(": ")[1],
        verified: true
      }
    };
    window.updatedData=updatedData;

    // Send the updated data to the backend using a POST request
    fetch('/update', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(updatedData)
    })
    .then(response => response.json())
    .then(data => {
      console.log('Data update successful:', data);
      $(this).parent().parent().parent().removeClass("active");
  
      // Update the corresponding product row with the new data
      const updatedCar = data.updatedCar;
      const productRow = document.getElementById(updatedCar._id); // <-- Use 'updatedCar._id' instead of 'window.id'
      if (productRow) {
        console.log(updatedCar._id)
        const carImageCell = productRow.querySelector('.product-cell.image');
        const statusCell = productRow.querySelector('.product-cell.plate.color .status');
        const carColorCell = productRow.querySelector('.product-cell.Car.color');
        const numberPlateColorCell = productRow.querySelector('.product-cell.plate.color:last-child');
    
        carImageCell.innerHTML = `
          <img src="${updatedCar.car_image.base64}" alt="image">
          <span>${updatedCar.number_plate_image.license_plate_text}</span>
        `;
        statusCell.class = 'status active' ;
        statusCell.textContent = 'verified' ;
        carColorCell.textContent = updatedCar.car_image.color;
        numberPlateColorCell.textContent = updatedCar.number_plate_image.color;
        const cameraIdCell = productRow.querySelector('.product-cell.CameraNumber');
        cameraIdCell.textContent = updatedCar.camera_id;
      }
    })
    .catch(error => {
      console.error('Error updating data:', error);
    });
  });

  $(".pagination .dot").on("click", function() {
    $(".dot").removeClass("current");
    $(this).addClass("current");
  });
});