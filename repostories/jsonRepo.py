import json
from pathlib import Path

from exceptions.customExceptions import (
    DatabaseError,
    NotFoundError,
    ValidationError,
)


class JsonRepo:
    def __init__(self, filePath, idField="id"):
        self.filePath = Path(filePath)
        self.idField = idField
        self.filePath.parent.mkdir(parents=True, exist_ok=True)

        if not self.filePath.exists():
            self.write([])

    def read(self):
        try:
            with self.filePath.open("r", encoding="utf-8") as file:
                content = file.read().strip()

            if not content:
                return []

            data = json.loads(content)

        except json.JSONDecodeError as error:
            raise DatabaseError("The JSON file has invalid format.") from error
        except PermissionError as error:
            raise DatabaseError("The JSON file cannot be accessed.") from error
        except FileNotFoundError:
            self.write([])
            return []

        if not isinstance(data, list):
            raise DatabaseError("The JSON file must contain a list.")

        return data

    def write(self, data):
        if not isinstance(data, list):
            raise ValidationError("Data must be a list.")

        temporaryPath = self.filePath.with_suffix(
            self.filePath.suffix + ".tmp"
        )

        try:
            with temporaryPath.open("w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
                file.write("\n")

            temporaryPath.replace(self.filePath)

        except PermissionError as error:
            raise DatabaseError("The JSON file cannot be written.") from error

    def getById(self, recordId):
        for record in self.getAll():
            if record.get(self.idField) == recordId:
                return record
        return None

    def getAll(self):
        return self.read()

    def add(self, data):
        if not isinstance(data, dict):
            raise ValidationError("A record must be a dictionary.")

        recordId = data.get(self.idField)
        if recordId is None:
            raise ValidationError("A record must have an ID.")

        records = self.getAll()
        if any(
            record.get(self.idField) == recordId
            for record in records
        ):
            raise ValidationError("A record with this ID already exists.")

        records.append(data)
        self.write(records)
        return data

    def update(self, recordId, updates):
        records = self.getAll()

        for index, record in enumerate(records):
            if record.get(self.idField) == recordId:
                updatedRecord = {**record, **updates}
                updatedRecord[self.idField] = recordId
                records[index] = updatedRecord
                self.write(records)
                return updatedRecord

        raise NotFoundError("Record was not found.")

    def delete(self, recordId):
        records = self.getAll()
        updatedRecords = [
            record
            for record in records
            if record.get(self.idField) != recordId
        ]

        if len(updatedRecords) == len(records):
            raise NotFoundError("Record was not found.")

        self.write(updatedRecords)
        return True