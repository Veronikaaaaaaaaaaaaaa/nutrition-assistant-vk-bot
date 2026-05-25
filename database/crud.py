import psycopg2
import psycopg2.extras
from database.db import get_connection

def ensure_user_exists(user_id):
    """Гарантирует, что пользователь есть в таблице users"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('INSERT INTO users (user_id) VALUES (%s) ON CONFLICT (user_id) DO NOTHING', (user_id,))
        conn.commit()

def save_questionnaire_and_report(user_id, user_data, results):
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            # Вставка анкеты
            cur.execute('''
                INSERT INTO questionnaires (user_id, gender, age, height, weight, activity_factor, goal)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            ''', (
                user_id,
                user_data["gender"],
                user_data["age"],
                user_data["height"],
                user_data["weight"],
                user_data["activity"],
                user_data["goal"]
            ))
            q_id = cur.fetchone()[0]
            # Вставка отчёта
            cur.execute('''
                INSERT INTO reports (questionnaire_id, calories, protein, fat, carbs, water, bmi)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            ''', (
                q_id,
                results["calories"],
                results["protein"],
                results["fat"],
                results["carbs"],
                results["water"],
                results["bmi"]
            ))
        conn.commit()
    except psycopg2.OperationalError as e:
        if conn:
            conn.rollback()
        print(f"Ошибка подключения к БД: {e}")
        raise  
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Ошибка при сохранении данных: {e}")
        raise
    finally:
        if conn:
            conn.close()

def get_reports_history(user_id, limit=None):
    """Возвращает список отчётов с данными анкеты (через JOIN)"""
    with get_connection() as conn:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            query = '''
                SELECT q.created_at, q.gender, q.height, q.weight, q.activity_factor, q.goal,
                       r.calories, r.protein, r.fat, r.carbs, r.water, r.bmi
                FROM questionnaires q
                JOIN reports r ON q.id = r.questionnaire_id
                WHERE q.user_id = %s
                ORDER BY q.created_at DESC
            '''
            if limit is not None:
                query += " LIMIT %s"
                cur.execute(query, (user_id, limit))
            else:
                cur.execute(query, (user_id,))
            return cur.fetchall()

def has_reports(user_id):
    """Проверяет, есть ли у пользователя хотя бы одна анкета"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT EXISTS(SELECT 1 FROM questionnaires WHERE user_id = %s)", (user_id,))
            return cur.fetchone()[0]