
USE bd_transporte;

-- PUNTO 1: Verificar registro de rutas, paradas y unidades de transporte

-- 1.1 Verificar Rutas registradas (junto con su tipo de transporte)
SELECT 
    r.id AS ruta_id,
    r.nombre AS ruta_nombre,
    tt.nombre AS tipo_transporte,
    r.estado
FROM ruta r
JOIN tipo_transporte tt ON r.tipo_transporte_id = tt.id;

-- 1.2 Verificar Paradas registradas (junto con su zona y macrodistrito)
SELECT 
    p.id AS parada_id,
    p.nombre AS parada,
    p.referencia,
    z.nombre AS zona,
    m.nombre AS macrodistrito,
    p.estado
FROM parada p
JOIN zona z ON p.zona_id = z.id
JOIN macrodistrito m ON z.macrodistrito_id = m.id;

-- 1.3 Verificar Unidades registradas
SELECT 
    id AS unidad_id, 
    placa, 
    marca, 
    modelo, 
    capacidad, 
    estado 
FROM unidad;

-- PUNTO 2: Verificar el orden de las paradas correspondientes a cada ruta

-- 2.1 Listar el recorrido completo ordenado por sentido y orden de parada
SELECT 
    r.nombre AS ruta,
    rec.sentido,
    rp.orden,
    p.nombre AS parada,
    p.referencia
FROM ruta r
JOIN recorrido rec ON r.id = rec.ruta_id
JOIN recorrido_parada rp ON rec.id = rp.recorrido_id
JOIN parada p ON rp.parada_id = p.id
ORDER BY r.nombre, rec.sentido, rp.orden;


-- PUNTO 3: Verificar horarios de salida y asignaciones de unidades

-- 3.1 Verificar Horarios de salida (por ruta, sentido y tipo de día)
SELECT 
    r.nombre AS ruta,
    rec.sentido,
    h.tipo_dia,
    h.hora_inicio,
    h.hora_fin,
    h.intervalo_min AS frec_minutos,
    CASE WHEN h.es_referencial = 1 THEN 'Sí' ELSE 'No' END AS referencial
FROM horario h
JOIN recorrido rec ON h.recorrido_id = rec.id
JOIN ruta r ON rec.ruta_id = r.id
ORDER BY r.nombre, h.tipo_dia;

-- 3.2 Verificar Asignaciones de Unidades a Rutas
SELECT 
    a.id AS asignacion_id,
    u.placa,
    r.nombre AS ruta,
    a.fecha_inicio,
    IFNULL(a.fecha_fin, 'Vigente') AS fecha_fin
FROM asignacion a
JOIN unidad u ON a.unidad_id = u.id
JOIN ruta r ON a.ruta_id = r.id;


-- PUNTO 4: Consultar rutas disponibles según una parada o zona

-- 4.1 Buscar rutas que pasan por una parada específica (Ej: 'Plaza Villarroel')
SELECT DISTINCT 
    r.nombre AS ruta_disponible,
    tt.nombre AS tipo_transporte,
    p.nombre AS parada_encontrada
FROM ruta r
JOIN tipo_transporte tt ON r.tipo_transporte_id = tt.id
JOIN recorrido rec ON r.id = rec.ruta_id
JOIN recorrido_parada rp ON rec.id = rp.recorrido_id
JOIN parada p ON rp.parada_id = p.id
WHERE p.nombre = 'Plaza Villarroel';

-- 4.2 Buscar rutas que pasan por una zona específica (Ej: 'Obrajes')
SELECT DISTINCT 
    r.nombre AS ruta_disponible,
    z.nombre AS zona,
    p.nombre AS parada_en_zona
FROM ruta r
JOIN recorrido rec ON r.id = rec.ruta_id
JOIN recorrido_parada rp ON rec.id = rp.recorrido_id
JOIN parada p ON rp.parada_id = p.id
JOIN zona z ON p.zona_id = z.id
WHERE z.nombre = 'Obrajes';


-- PUNTO 5: Reportes de frecuencias de salida y unidades asignadas

-- 5.1 Reporte de frecuencias de salida por ruta (Día Hábil)
SELECT 
    r.nombre AS ruta,
    h.hora_inicio,
    h.hora_fin,
    h.intervalo_min AS cada_cuantos_minutos
FROM horario h
JOIN recorrido rec ON h.recorrido_id = rec.id
JOIN ruta r ON rec.ruta_id = r.id
WHERE h.tipo_dia = 'DIA_HABIL'
ORDER BY r.nombre, h.hora_inicio;

-- 5.2 Reporte de conteo de unidades asignadas por ruta
SELECT 
    r.nombre AS ruta,
    COUNT(a.unidad_id) AS total_unidades_asignadas
FROM ruta r
LEFT JOIN asignacion a ON r.id = a.ruta_id
GROUP BY r.id, r.nombre
ORDER BY total_unidades_asignadas DESC;