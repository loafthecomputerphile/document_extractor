import { render } from "preact";
import { Router } from "wouter";
import { useHashLocation } from "wouter/use-hash-location";
import App from "./App";
import "./index.css";

render(
  <Router hook={useHashLocation}>
    <App />
  </Router>,
  document.getElementById("app")!,
);
