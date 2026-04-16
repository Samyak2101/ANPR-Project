const express = require('express');
const router = express.Router();
const session = require('express-session');
const Car = require('../models/numberPlate'); // Update this line with the correct path
const User = require('../models/users');
const isAuthenticated = (req, res, next) => {
  // Check if the session ID is present in the cookies
  const sessionId = req.session.userId;

  if (!sessionId) {
    // If no session ID is found, redirect to login
    return res.redirect('/login');
  }
  if (!user) {
    // If no user is found, redirect to login
    return res.redirect('/login');
  }
  next();

};

async function performSearch_id(productId) {
  try {
    const car = await Car.findById(productId);
    if (!car) {
      // If no document is found, return an error message
      return { error: true, message: 'Car not found' };
    }
    return { error: false, cars:[car] };
  } catch (err) {
    console.error(err);
    throw new Error('Error performing search by ID');
  }
}
async function performSearch_search_Term(searchTerm) {
  try {
    // Create a regular expression for partial string matching
    const regex = new RegExp(searchTerm, 'i');

    // Find documents where the license_plate_text field matches the regex
    const cars = await Car.find({
      'number_plate_image.license_plate_text': { $regex: regex }
    });

    if (cars.length === 0) {
      // If no documents are found, return an error message
      return { error: true, message: 'No cars found' };
    }

    return { error: false, cars };
  } catch (err) {
    console.error(err);
    throw new Error('Error performing search');
  }
}
async function performSearch(searchTerm, carColor, numberPlateColor, carType, verified) {
  try {
    const page = 0; // Set the initial page to 0 (adjust as needed)
    const limit = 12; // Set the limit for the number of results (adjust as needed)
    const search = searchTerm || "";
    let sort = "car_image.created_at"; // Set the sort option to "car_image.created_at" field

    // Prepare the filters
    let carColorFilter = [];
    if (carColor === "All Categories") {
      carColorFilter = await Car.distinct('car_image.color');
    } else {
      carColorFilter = carColor;
    }

    let numberPlateColorFilter = [];
    if (numberPlateColor === "All Categories") {
      numberPlateColorFilter = await Car.distinct('number_plate_image.color');
    } else {
      numberPlateColorFilter = numberPlateColor;
    }

    let carTypeFilter = [];
    if (carType === "All Categories") {
      carTypeFilter = await Car.distinct('car_image.car_type');
    } else {
      carTypeFilter = carType;
    }

    let verifiedFilter;
    if (verified === "All") {
      verifiedFilter = { $exists: true };
    } else if (verified === "true") {
      verifiedFilter = true;
    } else {
      verifiedFilter = false;
    }

    // Prepare the sort options
    let sortBy = {};
    sortBy[sort] = "desc"; // Sort in descending order for "car_image.created_at" field (newer first)

    const query = {
      "number_plate_image.license_plate_text": { $regex: search, $options: "i" }, // Search for searchTerm in the "car_image.base64" field
      "car_image.color": { $in: carColorFilter }, // Filter by car_image.color
      "number_plate_image.color": { $in: numberPlateColorFilter }, // Filter by number_plate_image.color
      "car_image.car_type": { $in: carTypeFilter }, // Filter by car_image.car_type
      verified: verifiedFilter // Filter by verified status
    };

    // Execute the query and fetch the search results
    const cars = await Car.find(query)
      .sort(sortBy);
    //.skip(page * limit)
    //.limit(limit);
    const total = await Car.countDocuments(query);
    const searchResults = {
      error: false,
      total,
      page: page + 1,
      limit,
      carColor: carColorFilter,
      numberPlateColor: numberPlateColorFilter,
      carType: carTypeFilter,
      verified: verifiedFilter,
      cars,
    };
    return searchResults;
  } catch (err) {
    console.error(err);
    throw new Error('Error performing search');
  }
}

router.get('/', (req, res) => {
  // Check if the sessionId cookie exists
  const sessionId = req.cookies.sessionId;

  if (!sessionId) {
    // If the sessionId cookie is not present, render the home page with not_logged set to true
    res.render('home/index', { not_logged: true });
  } else {
    // If the sessionId cookie is present, render the home page with not_logged set to false
    res.render('home/index', { not_logged: false });
  }
});

router.get('/login', (req, res) => {
  res.render('login_signup/index');
});
router.post('/login', async (req, res) => {
  const { email, password } = req.body;
  const user = await User.findOne({ email, password });
  if (!user) {
    return res.render('login_signup/index');
  }
  // Set the userId in the session
  req.session.userId = user.id;
  // Set a cookie with the session ID
  res.cookie('sessionId', req.session.userId);

  return res.render('home/index',{not_logged:false});
});
router.post('/signup', async (req, res) => {
  const { name, email, password } = req.body;
  // Create a new user
    const user = await User.create({name, email, password});
    if(!user)
    {
      return res.render('login_signup/index')
    }
    // Set the userId in the session
    req.session.userId = user.id;
    console.log(req.session.userId);
    res.cookie('sessionId', req.session.userId);
    // Set a cookie with t    res.cookie('sessionId', req.session.id);
    return res.render('home/index', { not_logged:false });
});
router.get('/search', async (req, res) => {
  try {
    const searchResults = await performSearch("", "All Categories", "All Categories","All Categories","All");
    res.render('search/index', { searchResults });
  } catch (err) {
    console.error(err);
    res.status(500).send("Internal Server Error");
  }
});
router.post('/search', async (req, res) => {
  try {
    console.log(req.body);
    const bodyAsString = JSON.stringify(req.body);
    console.log(Object.keys(req.body).length);
    if (Object.keys(req.body).length === 1 && req.body.searchTerm) {
      const { searchTerm } = req.body;
      const productId = searchTerm;
      console.log(searchTerm);
      const searchResults = await performSearch_search_Term(productId, "All Categories", "All Categories", "All Categories", "All");
      console.log(searchResults);
      return res.json(searchResults);
    } else if (Object.keys(req.body).length === 1 && req.body.productId) {
      const { productId } = req.body;
      const searchResults = await performSearch_id(productId);
      console.log(searchResults);
      return res.json(searchResults);
    } else if (Object.keys(req.body).length === 5) {
      const { searchTerm, carColor, numberPlateType, carType, verified } = req.body;
      const searchResults = await performSearch(searchTerm, carColor, numberPlateType, carType, verified);
      console.log(searchTerm, carColor, numberPlateType, carType, verified);
      console.log(searchResults);
      return res.json(searchResults);
    } else {
      res.status(400).send('Invalid request body');
    }
  } catch (error) {
    console.error(error);
    res.status(500).send("Internal Server Error");
  }
});
router.get('/streamer', async (req, res) => 
{
    res.render('streamer/index',{});
});
router.get('/logout', (req, res) => {
  res.clearCookie('sessionId');
  res.render('home/index',{not_logged:true});
});
router.post('/update', async (req, res) => {
  try {
    const { id, carData } = req.body;
    const carDataFromDB = await Car.findById(id);

    if (!carDataFromDB) {
      return res.status(404).json({ error: 'Car not found' });
    }

    const updatedCar = {
      track_id: carDataFromDB.track_id,
      camera_id: carData.camera_id,
      full_frame: carDataFromDB.full_frame,
      car_image: {
        created_at: carData.car_image.created_at,
        color: carData.car_image.color,
        base64: carDataFromDB.car_image.base64
      },
      number_plate_image: {
        base64: carDataFromDB.number_plate_image.base64,
        color: carData.number_plate_image.color,
        license_plate_text: carDataFromDB.number_plate_image.license_plate_text
      },
      verified: carData.verified
    };

    const updatedCarDocument = await Car.findByIdAndUpdate(id, updatedCar, { new: true });

    if (!updatedCarDocument) {
      return res.status(404).json({ error: 'Car not found' });
    }

    res.json({ success: true, updatedCar: updatedCarDocument });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Error updating car data' });
  }   
});
// routes/routes.js
router.get('/api/filters', async (req, res) => {
  try {
    const carColorOptions = await Car.distinct('car_image.color');
    const numberPlateColorOptions = await Car.distinct('number_plate_image.color');
    const carTypeOptions = await Car.distinct('car_image.car_type'); // Add this line

    res.json({ carColorOptions, numberPlateColorOptions, carTypeOptions });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Failed to fetch filter options' });
  }
});
module.exports = router;