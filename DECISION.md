### 📄 Evaluación técnica: migración vs microservicio

#### 📌 Contexto

El proyecto `ec_alert` requiere Python >= 3.10 por soporte a largo plazo y nuevas dependencias, pero utiliza paquetes internos (`db`, `ec_mattermost`) que están diseñados para Python 3.8 y en producción.

Estos paquetes:

* Están desplegados directamente en Airflow y usados por otros procesos.
* No tienen aislamiento (virtualenv ni contenedores) en producción.
* Usan `distutils`, que será eliminado en Python 3.12.
* Dependen de versiones antiguas de `numpy`, `pandas`, etc., que bloquean el upgrade global.

---

#### 🤨 Opciones consideradas

| Opcion                                       | Descripción                                                               | Pros                                                      | Contras                                                                          |
| -------------------------------------------- | ------------------------------------------------------------------------- | --------------------------------------------------------- | -------------------------------------------------------------------------------- |
| **1. Usar tal cual (sin cambios)**           | Instalar `db` y `ec_mattermost` directamente en `ec_alert`                | Fácil, rápido, menos trabajo inicial                      | ❌ Incompatible con Python 3.10+, ❌ Alto riesgo para producción                   |
| **2. Crear microservicio**                   | Servir lógica del paquete como APIs vía FastAPI                           | ✅ Desacoplado, ✅ Compatible con 3.10+, ✅ Escalable        | ⚠️ Coste infra, ⚠️ Latencia, ⚠️ Nuevas dependencias, ⚠️ Mantenimiento            |
| **3. Crear un fork limpio (ej: `db_alert`)** | Copiar solo lo necesario del paquete, con `setuptools`, numpy>=1.21, etc. | ✅ Aislado, ✅ Compatible con 3.10+, ✅ Sin tocar producción | ⚠️ Copiar/mantener duplicado, ⚠️ Potencial divergencia futura                    |
| **4. Contenerizar entorno Airflow**          | Migrar entorno a Docker/conda con versiones separadas                     | ✅ Compatible con todo, ✅ Estable a futuro                 | ⚠️ Proyecto mayor, ⚠️ Requiere tiempo e infra, ⚠️ Posible refactor de otros DAGs |

---

#### ✅ Decisión preferida (provisional)

**Opción 3 – Fork limpio de `db` y `ec_mattermost` (como `db_alert` y `mattermost_alert`)**

> Justificación:
>
> * Permite desarrollar `ec_alert` en Python >= 3.10.
> * No afecta a producción.
> * Aísla lógica sin latencia de red ni nueva infra.
> * Es fácilmente portable si en el futuro se convierte en microservicio real.

> 🔐 Actualmente, todo está implementado sobre Python 3.8 para poder reutilizar los paquetes existentes. Sin embargo, **esta es una solución temporal** y deberá migrarse en algún momento.

---

#### 📝 Condiciones para ejecutar la migración

* [ ] Evaluar qué funciones o módulos concretos usa `ec_alert` de `db` y `ec_mattermost`.
* [ ] Crear forks (`db_alert`, `mattermost_alert`) con solo lo necesario.
* [ ] Migrar `setup.py` a `setuptools` moderno (PEP 517/518).
* [ ] Subir versión de `numpy`, `pandas` y confirmar compatibilidad con Python 3.10+.
* [ ] Instalar en editable (`pip install -e .`) y probar flujo completo.
* [ ] Documentar dependencias en `requirements.txt`.

---

#### 🕒 Tareas pendientes o bloqueantes

* [ ] Confirmar si Airflow migrará pronto a Python > 3.8.
* [ ] Definir si `ec_alert` vivirá en entorno contenedorizado o se mantendrá como paquete integrado.
* [ ] Identificar si `db` y `ec_mattermost` tienen CI/CD o tests que deban mantenerse en el fork.

---

#### 🗓️ Revisión

**Fecha objetivo para definir la estrategia de migración definitiva:** *(por establecer según roadmap de Airflow y mantenimiento de paquetes internos)*
