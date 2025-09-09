import { initializeApp } from "firebase/app";
import { getDatabase } from "firebase/database";

const firebaseConfig = {
  apiKey: "AIzaSyACq_OJJ1RAEtPFNBSBPNuDHKGmpBENrBE",
  authDomain: "bmapp-e67d8.firebaseapp.com",
  databaseURL: "https://bmapp-e67d8-test.asia-southeast1.firebasedatabase.app/",
  projectId: "bmapp-e67d8",
  storageBucket: "bmapp-e67d8.firebasestorage.app",
  messagingSenderId: "505147122687",
  appId: "1:505147122687:web:6f45cbd97e3761059c3dca",
  measurementId: "G-DSGP22BGDE",
};

// Firebase 초기화
const app = initializeApp(firebaseConfig);

// Realtime Database 인스턴스 생성
export const database = getDatabase(app);
