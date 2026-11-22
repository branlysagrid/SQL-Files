PRAGMA foreign_keys = ON;

-- Sample record for Task 7: student with no course enrollments.
INSERT OR IGNORE INTO student (id, name, dept_name, tot_cred)
VALUES (1008, 'James Miller', 'Physics', 0);

-- Task 1: Courses whose credits exceed the average credits of all courses.
-- Scalar subquery.
SELECT course_id, title, credits
FROM course
WHERE credits > (
    SELECT AVG(credits)
    FROM course
)
ORDER BY course_id;


-- Task 2: Instructors earning more than the average salary in their own department.
-- Correlated subquery.
SELECT i.id, i.name, i.dept_name, i.salary
FROM instructor AS i
WHERE i.salary > (
    SELECT AVG(i2.salary)
    FROM instructor AS i2
    WHERE i2.dept_name = i.dept_name
)
ORDER BY i.dept_name, i.id;


-- Task 3: Departments offering more courses than Mathematics.
-- The subquery calculates the reference department's course count.
SELECT c.dept_name, COUNT(*) AS course_count
FROM course AS c
GROUP BY c.dept_name
HAVING COUNT(*) > (
    SELECT COUNT(*)
    FROM course
    WHERE dept_name = 'Mathematics'
)
ORDER BY course_count DESC, c.dept_name;


-- Task 4: Courses that are prerequisites for at least one other course
-- and were taught in Fall 2026. EXISTS checks the prerequisite relationship.
SELECT DISTINCT c.course_id, c.title
FROM course AS c
WHERE EXISTS (
    SELECT 1
    FROM prereq AS p
    WHERE p.prereq_id = c.course_id
)
AND EXISTS (
    SELECT 1
    FROM teaches AS t
    WHERE t.course_id = c.course_id
      AND t.semester = 'Fall'
      AND t.year = 2026
)
ORDER BY c.course_id;


-- Task 5: Students outside Physics whose total credits exceed those
-- of every student in Physics. SQLite has no ALL operator, so MAX is used.
SELECT s.id, s.name, s.dept_name, s.tot_cred
FROM student AS s
WHERE s.dept_name <> 'Physics'
  AND s.tot_cred > (
      SELECT MAX(s2.tot_cred)
      FROM student AS s2
      WHERE s2.dept_name = 'Physics'
  )
ORDER BY s.tot_cred DESC, s.id;


-- Task 6: Students who have taken at least one course also taken by
-- reference student 1001 (Lina Mensah). Exclude the reference student
-- and use DISTINCT to eliminate duplicates.
SELECT DISTINCT s.id, s.name
FROM student AS s
JOIN takes AS t
  ON t.id = s.id
WHERE s.id <> 1001
  AND t.course_id IN (
      SELECT t_ref.course_id
      FROM takes AS t_ref
      WHERE t_ref.id = 1001
  )
ORDER BY s.id;


-- Task 7: Students who have not taken any courses.
-- NOT EXISTS checks for the absence of enrollment rows.
SELECT s.id, s.name
FROM student AS s
WHERE NOT EXISTS (
    SELECT 1
    FROM takes AS t
    WHERE t.id = s.id
)
ORDER BY s.id;


-- Task 8: CTE calculates distinct courses taken by each enrolled student.
-- The second CTE calculates the average course count among enrolled students.
WITH student_course_counts AS (
    SELECT s.id, s.name, COUNT(DISTINCT t.course_id) AS course_count
    FROM student AS s
    JOIN takes AS t
      ON t.id = s.id
    GROUP BY s.id, s.name
),
average_course_count AS (
    SELECT AVG(course_count) AS avg_count
    FROM student_course_counts
)
SELECT sc.id, sc.name, sc.course_count
FROM student_course_counts AS sc
CROSS JOIN average_course_count AS ac
WHERE sc.course_count > ac.avg_count
ORDER BY sc.course_count DESC, sc.id;
