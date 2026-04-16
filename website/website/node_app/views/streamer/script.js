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

$("#sidebar-list-item-stream").on("click", function() {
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
const searchBar = document.querySelector('.search-bar');