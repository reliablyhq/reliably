FROM node:18-bullseye-slim as builder

ARG CUSTOMER_ENVFILE

ENV DEV=True
ENV MODE=development

WORKDIR /usr/src/app
COPY package*.json ./
RUN npm install

COPY . .
RUN npm run init-customer --customer=${{CUSTOMER_ENVFILE}}
RUN npm run build

FROM nginx:mainline

COPY nginx.conf /etc/nginx/conf.d/web.conf
COPY --from=builder /usr/src/app/dist /usr/share/nginx/html
