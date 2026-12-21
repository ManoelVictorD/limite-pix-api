import http from "k6/http";
import { check } from "k6";

export const options = {
  vus: 10,
  duration: "30s",
  thresholds: { http_req_duration: ["p(95)<300"], http_req_failed: ["rate<0.01"] },
};

const corpo = JSON.stringify({
  tipo_conta: "pessoa_natural",
  saldo_anterior: 1000,
  creditos: [{ valor: 10000, recebido_em: "2027-03-05T21:00:00" }],
  pagamentos: [],
  referencia: "2027-03-06T10:00:00",
});

export default function () {
  const resposta = http.post("http://127.0.0.1:8000/v1/calcular", corpo, {
    headers: { "Content-Type": "application/json" },
  });
  check(resposta, { "status 200": (r) => r.status === 200 });
}
