import json
from pathlib import Path

from exceptions.customExceptions import (
    DatabaseError,
    NotFoundError,
    ValidationError,
)


class JsonRepository:
    def __init__(self, filePath, idField="id"):
        self.filePath = Path(filePath)
        self.idField = idField
        self.filePath.parent.mkdir(parents=True, exist_ok=True)

        if not self.filePath.exists():
            self.write([])

    def read(self):
        try:
            with self.filePath.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as error:
            raise DatabaseError("The JSON file has invalid format.") from error
        except PermissionError as error:
            raise DatabaseError("The JSON file cannot be accessed.") from error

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
        for record in self.read():
            if record.get(self.idField) == recordId:
                return record
        return None

    def getAll(self):
        return self.read()

    def add(self, data):
        if not isinstance(data, dict):
            raise ValidationError("A record must be a dictionary.")

        records = self.read()
        recordId = data.get(self.idField)

        if recordId is None:
            raise ValidationError("A record must have an ID.")

        if any(record.get(self.idField) == recordId for record in records):
            raise ValidationError("A record with this ID already exists.")

        records.append(data)
        self.write(records)
        return data

    def update(self, recordId, updates):
        records = self.read()

        for index, record in enumerate(records):
            if record.get(self.idField) == recordId:
                updatedRecord = {**record, **updates}
                updatedRecord[self.idField] = recordId
                records[index] = updatedRecord
                self.write(records)
                return updatedRecord

        raise NotFoundError("Record was not found.")

    def delete(self, recordId):
        records = self.read()
        updatedRecords = [
            record
            for record in records
            if record.get(self.idField) != recordId
        ]

        if len(updatedRecords) == len(records):
            raise NotFoundError("Record was not found.")

        self.write(updatedRecords)
        return True