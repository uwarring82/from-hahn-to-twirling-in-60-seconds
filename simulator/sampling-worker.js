import { samplePilot } from './sampling.js';
self.onmessage = ({ data }) => {
  try {
    self.postMessage({ result: samplePilot(data.settings, data.sampling) });
  } catch (error) {
    self.postMessage({ error: error.message });
  }
};
