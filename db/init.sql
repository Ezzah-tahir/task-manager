-- Create the tasks table
CREATE TABLE IF NOT EXISTS tasks (
    id          SERIAL PRIMARY KEY,
    title       VARCHAR(100) NOT NULL,
    description TEXT         NOT NULL DEFAULT '',
    completed   BOOLEAN      NOT NULL DEFAULT FALSE,
    created_at  TIMESTAMP    NOT NULL DEFAULT NOW()
);

INSERT INTO tasks (title, description, completed) VALUES
    ('Install Docker',       'Install Docker Engine and Compose on all machines', TRUE),
    ('Write Flask routes',   'Add, edit, complete and delete',                    FALSE),
    ('Create Dockerfile',    'Slim base image with non-root user',                FALSE);

    