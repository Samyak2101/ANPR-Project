const mongoose = require('mongoose');

const CarSchema = new mongoose.Schema({
  track_id: {
    type: Number,
    required: true
  },
  camera_id: {
    type: String,
    required: true
  },
  full_frame:{
    type: String,
    required: true
  },
  car_image: {
    created_at: {
      type: Date,
      required: true
    },
    color: {
      type: String
    },
    base64: {
      type: String,
      required: true
    },
    car_type: {
      type: String,
      required: true
    } 
  },
  number_plate_image: {
    base64: {
      type: String,
      required: true
    },
    color: {
      type: String,
      required: true
    },
    license_plate_text: {
      type: String,
      required: true
    }
  },
  verified: {
    type: Boolean,
    required: true,
    default: false
  }
});

module.exports =mongoose.model('numberPlate', CarSchema)