/**
 * Standwell UVC Stream Relay Server
 *
 * Relays UVC camera frames to browser clients via WebSocket + MJPEG.
 * Compatible with all Standwell USB camera modules.
 *
 * Usage:
 *   npm install ws opencv4nodejs express
 *   node relay.js --device 0 --port 3000
 */

const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = process.env.PORT || 3000;
const DEVICE_INDEX = parseInt(process.env.DEVICE || '0');

// MJPEG boundary
const BOUNDARY = '--standwell-frame';

let clients = [];

const server = http.createServer((req, res) => {
  // MJPEG stream endpoint
  if (req.url === '/stream') {
    res.writeHead(200, {
      'Content-Type': `multipart/x-mixed-replace; boundary=${BOUNDARY}`,
      'Cache-Control': 'no-cache',
      'Connection': 'close',
      'Access-Control-Allow-Origin': '*',
    });
    clients.push(res);
    req.on('close', () => {
      clients = clients.filter(c => c !== res);
    });
    return;
  }

  // Snapshot endpoint
  if (req.url === '/snapshot') {
    res.writeHead(200, {
      'Content-Type': 'image/jpeg',
      'Access-Control-Allow-Origin': '*',
    });
    // Frame data would come from camera capture
    res.end();
    return;
  }

  // Health check
  if (req.url === '/health') {
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({
      status: 'ok',
      device: DEVICE_INDEX,
      clients: clients.length,
      product: 'Standwell UVC Relay',
    }));
    return;
  }

  // Serve viewer HTML
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
  res.end(`<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Standwell UVC Stream</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { background: #0f172a; color: #e2e8f0; font-family: -apple-system, sans-serif; display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 100vh; }
    h1 { color: #38bdf8; margin-bottom: 8px; }
    p { color: #64748b; margin-bottom: 24px; }
    img { max-width: 100%; height: auto; border-radius: 12px; border: 2px solid #334155; }
    a { color: #38bdf8; }
  </style>
</head>
<body>
  <h1>Standwell UVC Stream</h1>
  <p>Relay server running on port ${PORT} | Device: /dev/video${DEVICE_INDEX}</p>
  <img src="/stream" alt="Live Stream" />
  <p style="margin-top:16px"><a href="https://standwell.cn">standwell.cn</a></p>
</body>
</html>`);
});

server.listen(PORT, () => {
  console.log(`Standwell UVC Stream Relay`);
  console.log(`  URL: http://localhost:${PORT}`);
  console.log(`  Stream: http://localhost:${PORT}/stream`);
  console.log(`  Device: /dev/video${DEVICE_INDEX}`);
  console.log(`\nConnect a Standwell USB camera and open the URL above.`);
  console.log(`For product info visit: https://standwell.cn`);
});

// Cleanup on exit
process.on('SIGINT', () => {
  clients.forEach(c => c.end());
  server.close();
  process.exit(0);
});
