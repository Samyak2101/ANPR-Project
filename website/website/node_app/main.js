// imports
require('dotenv').config();
const express = require('express');
const mongoose = require('mongoose');
const session = require('express-session');
const cors = require('cors');
const app = express();
const PORT = process.env.PORT || 4000;
const cookieParser = require('cookie-parser');

// Use the cookie-parser middleware
app.use(cookieParser());

// Import and use your routes
const routes = require('./routes/routes');

// Middlewares for parsing request bodies
app.use(express.urlencoded({ extended: false }));
app.use(express.json());

// Database connection
// Database connection
// mongoose.connect('mongodb+srv://rajpriyam857885:PRIYAM8578@@cluster0.edpkxaj.mongodb.net/pridb?retryWrites=true&w=majority', { useNewUrlParser: true, useUnifiedTopology: true });
// Database connection
mongoose.connect('mongodb://localhost:27017/gote', { useNewUrlParser: true, useUnifiedTopology: true });

const db = mongoose.connection;
db.on("error", (error) => console.log(error));
db.once("open", () => console.log("system connected to database"));

// CORS middleware
app.use(cors());

// Set up the session middleware
app.use(session({
  secret: '1234', // Replace with a strong secret key
  resave: false,
  saveUninitialized: true,
  // cookie: { secure: true } // Add this line if you're using HTTPS
}));

app.use((req, res, next) => {
  res.locals.message = req.session.message;
  delete req.session.message;
  next();
});

// Set template engine
app.set('view engine', "ejs");

// Use your routes
app.use('/', routes);

app.listen(PORT, () => {
  console.log(`server started at http://localhost:${PORT}`);
});