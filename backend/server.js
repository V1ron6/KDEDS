import { app } from "./src/app.js";
import { env } from "./src/config/env.js";

app.listen(env.port, () => {
  console.log(`${env.appName} running on http://127.0.0.1:${env.port}`);
});
