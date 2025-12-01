FROM node:20-alpine

WORKDIR /app

COPY package*.json ./

# Clean install with legacy peer deps
RUN rm -rf node_modules package-lock.json && \
    npm install --legacy-peer-deps --verbose

COPY . .

# Build will happen on container start
CMD ["sh", "-c", "npm run build && npm start"]
