FROM node:18-bullseye-slim as builder

ENV DEV=True
ENV MODE=development

WORKDIR /usr/src/app
COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

FROM nginx:mainline

COPY nginx-dev.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /usr/src/app/dist /usr/share/nginx/html
