"""Reproducible get_progress benchmark; uses a temporary disk database."""
import json
import math
import os
import platform
import sqlite3
import statistics
import tempfile
import time
import tracemalloc
from pathlib import Path

os.environ.pop('TEST_MODE', None)
import db
import services


def measure():
    results = []
    for size in (1000, 10000, 100000):
        with tempfile.TemporaryDirectory() as folder:
            db.DB_PATH = Path(folder) / 'bench.db'
            db.init_db()
            conn = db.get_conn()
            conn.executemany('INSERT INTO users VALUES (?,?,?,?)', [(1, 'Teacher', 't@example.com', 'instructor'), (2, 'Student', 's@example.com', 'student')])
            conn.executemany('INSERT INTO courses (id,title,instructor_id) VALUES (?,?,1)', [(i, f'Course {i}') for i in range(1, 101)])
            conn.executemany('INSERT INTO enrollments (id,student_id,course_id) VALUES (?,2,?)', [(i, i) for i in range(1, 101)])
            conn.executemany('INSERT INTO lessons (id,course_id,title) VALUES (?,?,?)', [(i, (i-1)%100+1, f'Lesson {i}') for i in range(1, size+1)])
            conn.executemany('INSERT INTO completed_lessons (enrollment_id,lesson_id) VALUES (?,?)', [((i-1)%100+1, i) for i in range(1, size//2+1)])
            conn.commit()
            for indexed in (False, True):
                if indexed:
                    conn.execute('CREATE INDEX idx_lessons_course ON lessons(course_id)')
                    conn.execute('CREATE INDEX idx_completed_enrollment_lesson ON completed_lessons(enrollment_id,lesson_id)')
                    conn.commit()
                plans = [list(r) for r in conn.execute('EXPLAIN QUERY PLAN SELECT COUNT(*) FROM lessons WHERE course_id=1')]
                for _ in range(20):
                    assert services.get_progress(1) == 50.0
                times = []
                for _ in range(200):
                    start = time.perf_counter_ns()
                    value = services.get_progress(1)
                    times.append((time.perf_counter_ns()-start)/1e6)
                    assert value == 50.0
                tracemalloc.start()
                for _ in range(50):
                    services.get_progress(1)
                _, peak = tracemalloc.get_traced_memory()
                tracemalloc.stop()
                row = dict(lessons=size, completed=size//2, indexed=indexed, repetitions=200,
                           mean_ms=statistics.mean(times), median_ms=statistics.median(times),
                           p95_ms=sorted(times)[math.ceil(.95*len(times))-1],
                           throughput=1000/statistics.mean(times), python_peak_kib=peak/1024,
                           db_kib=db.DB_PATH.stat().st_size/1024, plan=plans)
                results.append(row)
                print(f"N={size:6} indexed={str(indexed):5} median={row['median_ms']:.3f} ms p95={row['p95_ms']:.3f} ms ops/s={row['throughput']:.1f} Python peak={row['python_peak_kib']:.1f} KiB", flush=True)
            conn.close()
    output = dict(python=platform.python_version(), platform=platform.platform(), processor=platform.processor(), sqlite=sqlite3.sqlite_version, results=results)
    Path('benchmark_results.json').write_text(json.dumps(output, indent=2), encoding='utf-8')


if __name__ == '__main__':
    measure()
