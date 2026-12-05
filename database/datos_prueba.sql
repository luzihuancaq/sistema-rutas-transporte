insert into rol (id, nombre) values
  (1, 'administrador'),
  (2, 'operador');
insert into tipo_transporte (id, nombre) values
  (1, 'minibús'),
  (2, 'trufi'),
  (3, 'micro'),
  (4, 'puma katari'),
  (5, 'mi teleférico');
insert into macrodistrito (id, nombre) values
  (1, 'Macrodistrito Centro'),
  (2, 'Macrodistrito Sur');
insert into zona (id, macrodistrito_id, nombre) values
  (1, 1, 'San Jorge'),
  (2, 1, 'Miraflores'),
  (3, 2, 'Obrajes'),
  (4, 2, 'Calacoto');
insert into parada (id, zona_id, nombre, referencia, estado) values
  (1, 1, 'Plaza Isabel La Católica',  'Rotonda principal Av. Arce', 'Activa'),
  (2, 2, 'Plaza Villarroel',  'Frente a la estación Mi Teleférico Línea Blanca',    'Activa'),
  (3, 2, 'Plaza Triangula', 'Esquina Av. Saavedra y Calle Lucas Jaimes',  'Activa'),
  (4, 3, 'Calle 17 de Obrajes',  'Pasarela peatonal Av. Hernando Siles', 'Activa'),
  (5, 4, 'Calle 21 de Calacoto',  'Frente a Iglesia San Miguel',       'Activa');
insert into ruta (id, tipo_transporte_id, nombre, descripcion, estado) values
  (1, 1, 'Línea 212', 'Ruta troncal Villa Fátima - Calacoto vía Miraflores y Obrajes', 'Activa'),
  (2, 2, 'Trufi 404', 'Servicio directo Sopocachi - Zona Sur', 'Activa'),
  (3, 3, 'Micro M-15', 'Ruta Cementerio General - Miraflores - Villa Fátima', 'Activa');
insert into recorrido (id, ruta_id, sentido, descripcion, estado) values
  (1, 1, 'IDA', 'Villa Fátima -> Miraflores -> San Jorge -> Obrajes -> Calacoto', 'Activo'),
  (2, 1, 'VUELTA', 'Calacoto -> Obrajes -> San Jorge -> Miraflores -> Villa Fátima', 'Activo'),
  (3, 2, 'IDA', 'Sopocachi -> San Jorge -> Obrajes -> Calacoto', 'Activo'),
  (4, 3, 'IDA', 'Cementerio -> Sopocachi -> Miraflores -> Villa Fátima', 'Activo');
insert into recorrido_parada (recorrido_id, parada_id, orden) values
  (1, 1, 1),
  (1, 2, 2),
  (1, 3, 3),
  (1, 4, 4),
  (1, 5, 5),
  (2, 5, 1),
  (2, 4, 2),
  (2, 3, 3),
  (2, 2, 4),
  (2, 1, 5),
  (3, 3, 2),
  (3, 5, 3);
insert into unidad (id, placa, marca, modelo, capacidad, estado) values
  (1, '4521-KLP', 'Toyota', 'Hiace 2019', 14, 'Operativa'),
  (2, '3890-TBN', 'Nissan', 'Urvan 2020', 15, 'Operativa'),
  (3, '5104-RFD', 'Toyota', 'Corolla 2018', 4, 'Operativa'),
  (4, '2987-LPM', 'Mercedes-Benz', 'LO-915', 32, 'Operativa'),
  (5, '4112-XYZ', 'King Long', 'XMQ6531', 14, 'Mantenimiento');
insert into asignacion (id, unidad_id, ruta_id, fecha_inicio, fecha_fin) values
  (1, 1, 1, '2026-11-01', NULL),
  (2, 2, 1, '2026-11-01', NULL),
  (3, 3, 2, '2026-11-10', NULL),
  (4, 4, 3, '2026-01-01', '2026-06-30');
insert into horario (recorrido_id, tipo_dia, hora_inicio, hora_fin, intervalo_min, es_referencial) values
  (1, 'DIA_HABIL',        '05:30:00', '21:00:00',  8, 1),
  (2, 'DIA_HABIL',        '06:00:00', '21:30:00',  8, 1),
  (3, 'DIA_HABIL',        '06:00:00', '20:00:00', 10, 1),
  (4, 'SABADO',           '07:00:00', '21:00:00', NULL, 0);
insert into usuario (rol_id, nombre, correo, password_hash, estado) values
  (1, 'Administrador de prueba', 'admin@ejemplo.com', ' scrypt:32768:8:1$hzumL06BGRPIez52$8015039edb1d6c2213fd3840945a072222c3f9b25fae3f9f591fb14e60a1c6fd883697e3f1152f947bd6f18c49c32d0ac5633c110860b3407867d822503743b4', 'Activa'),
  (2, 'Operador de prueba', 'operador@ejemplo.com', ' scrypt:32768:8:1$82UqEY6XT74l8g19$6672fd3240264a1ff03b276cde55501d96a2ee0e0d5b070c663632cdccf1d2dca4fcc082307f88dafc44d8f1e72bceb46b4307872c9288c103109f6ce7aebe42', 'Activa');
