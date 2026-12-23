-- MORPHIA: link each My Groups group to its own chat room.
-- The application also applies this migration automatically at login.
ALTER TABLE chat_rooms MODIFY project_id BIGINT UNSIGNED NULL;
ALTER TABLE chat_rooms ADD COLUMN morphia_group_id BIGINT UNSIGNED NULL;
CREATE UNIQUE INDEX uq_chat_morphia_group ON chat_rooms(morphia_group_id);
ALTER TABLE chat_rooms
  ADD CONSTRAINT fk_chat_morphia_group
  FOREIGN KEY (morphia_group_id) REFERENCES morphia_groups(id) ON DELETE CASCADE;

-- Keep My Groups while allowing its linked chat room to be deleted independently.
ALTER TABLE morphia_groups
  ADD COLUMN chat_enabled TINYINT(1) NOT NULL DEFAULT 1;
