create table tipo_transporte (
  id      int auto_increment primary key,
  nombre  varchar(50) not null,
  constraint uq_tipo_transporte_nombre unique (nombre)
); 
create table macrodistrito (
  id      int auto_increment primary key,
  nombre  varchar(80) not null,
  constraint uq_macrodistrito_nombre unique (nombre)
);
create table rol (
  id      int auto_increment primary key,
  nombre  varchar(30) not null,
  constraint uq_rol_nombre unique (nombre)
);
create table unidad (
  id           int auto_increment primary key,
  placa        varchar(15) not null,
  marca        varchar(50),
  modelo       varchar(50),
  capacidad    int not null,
  estado       varchar(20) not null,
  constraint uq_unidad_placa unique (placa)
);
create table zona (
  id                int auto_increment primary key,
  macrodistrito_id  int not null,
  nombre            varchar(100) not null,
  foreign key (macrodistrito_id) references macrodistrito (id)
); 
create table parada (
  id          int auto_increment primary key,
  zona_id     int not null,
  nombre      varchar(120) not null,
  referencia  varchar(200) not null,
  estado      varchar(20) not null,
  foreign key (zona_id) references zona (id)
);
create table ruta (
  id                  int auto_increment primary key,
  tipo_transporte_id  int not null,
  nombre              varchar(100) not null,
  descripcion         varchar(255),
  estado              varchar(20) not null,
  foreign key (tipo_transporte_id) references tipo_transporte (id)
);
create table recorrido (
  id           int auto_increment primary key,
  ruta_id      int not null,
  sentido      enum('ida','vuelta') not null,
  descripcion  varchar(150),
  estado       varchar(20) not null,
  foreign key (ruta_id) references ruta (id)
);
create table recorrido_parada (
  recorrido_id  int not null,
  parada_id     int not null,
  orden         int not null,
  primary key (recorrido_id, parada_id),
  foreign key (recorrido_id) references recorrido (id) on delete cascade,
  foreign key (parada_id) references parada (id)
);
create table horario (
  id              int auto_increment primary key,
  recorrido_id    int not null,
  tipo_dia        enum('dia_habil','sabado','domingo_feriado') not null,
  hora_inicio     time not null,
  hora_fin        time not null,
  intervalo_min   int,
  es_referencial  tinyint(1) not null default 0,
  foreign key (recorrido_id) references recorrido (id)
);
create table asignacion (
  id            int auto_increment primary key,
  unidad_id     int not null,
  ruta_id       int not null,
  fecha_inicio  date not null,
  fecha_fin     date,
  foreign key (unidad_id) references unidad (id),
  foreign key (ruta_id) references ruta (id)
);
create table usuario (
  id             int auto_increment primary key,
  rol_id         int not null,
  nombre         varchar(100) not null,
  correo         varchar(120) not null,
  password_hash  varchar(255) not null,
  estado         varchar(20) not null,
  constraint uq_usuario_correo unique (correo),
  foreign key (rol_id) references rol (id)
);
