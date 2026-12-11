import os
from uuid import uuid4

from flask import (
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from werkzeug.utils import secure_filename

from app.extensions import db
from app.models import FileRecord
from app.analytics import get_file_statistics
from expert_system import recommend_file_record


def register_routes(app):
    @app.route("/analytics", methods=["GET"])
    def analytics():
        stats = get_file_statistics()
        return render_template("analytics.html", stats=stats)

    @app.route("/")
    def index():
        search_query = request.args.get("q", "").strip()
        selected_type = request.args.get("file_type", "")
        sort_by = request.args.get("sort", "date")

        query = FileRecord.query

        if search_query:
            query = query.filter(
                FileRecord.original_name.ilike(
                    f"%{search_query}%"
                )
            )

        if selected_type:
            query = query.filter(
                FileRecord.file_type == selected_type
            )

        if sort_by == "name":
            query = query.order_by(
                FileRecord.original_name.asc()
            )
        elif sort_by == "size":
            query = query.order_by(
                FileRecord.size.desc()
            )
        else:
            query = query.order_by(
                FileRecord.created_at.desc()
            )

        files = query.all()

        file_types = [
            row[0]
            for row in db.session.query(
                FileRecord.file_type
            ).distinct().filter(
                FileRecord.file_type.isnot(None)
            ).all()
        ]

        return render_template(
            "index.html",
            files=files,
            search_query=search_query,
            selected_type=selected_type,
            sort_by=sort_by,
            file_types=file_types,
        )

    @app.route("/upload", methods=["POST"])
    def upload_file():
        uploaded_file = request.files.get("file")

        if uploaded_file is None or uploaded_file.filename == "":
            return redirect(url_for("index"))

        original_name = uploaded_file.filename
        safe_name = secure_filename(original_name)

        if not safe_name:
            safe_name = "uploaded_file"

        storage_name = f"{uuid4().hex}_{safe_name}"

        upload_folder = current_app.config["UPLOAD_FOLDER"]
        file_path = os.path.join(
            upload_folder,
            storage_name,
        )

        uploaded_file.save(file_path)

        file_record = FileRecord(
            original_name=original_name,
            storage_name=storage_name,
            file_type=uploaded_file.mimetype,
            size=os.path.getsize(file_path),
        )

        db.session.add(file_record)
        db.session.commit()

        return redirect(url_for("index"))

    @app.route("/api/files", methods=["GET"])
    def api_get_files():
        files = FileRecord.query.order_by(
            FileRecord.created_at.desc()
        ).all()

        result = []

        for file in files:
            result.append({
                "id": file.id,
                "original_name": file.original_name,
                "file_type": file.file_type,
                "size": file.size,
                "created_at": file.created_at.isoformat(),
                "folder_id": file.folder_id,
                "tags": [tag.name for tag in file.tags],
            })

        return jsonify({
            "files": result,
            "count": len(result),
        })

    @app.route("/api/files", methods=["POST"])
    def api_upload_file():
        uploaded_file = request.files.get("file")

        if uploaded_file is None or uploaded_file.filename == "":
            return jsonify({
                "error": "Файл не выбран"
            }), 400

        original_name = uploaded_file.filename
        safe_name = secure_filename(original_name)

        if not safe_name:
            safe_name = "uploaded_file"

        storage_name = f"{uuid4().hex}_{safe_name}"

        upload_folder = current_app.config["UPLOAD_FOLDER"]
        file_path = os.path.join(
            upload_folder,
            storage_name,
        )

        uploaded_file.save(file_path)

        file_record = FileRecord(
            original_name=original_name,
            storage_name=storage_name,
            file_type=uploaded_file.mimetype,
            size=os.path.getsize(file_path),
        )

        db.session.add(file_record)
        db.session.commit()

        return jsonify({
            "message": "Файл успешно загружен",
            "file": {
                "id": file_record.id,
                "original_name": file_record.original_name,
                "file_type": file_record.file_type,
                "size": file_record.size,
            },
        }), 201

    @app.route(
        "/api/files/<int:file_id>",
        methods=["PUT"],
    )
    def api_update_file(file_id):
        file_record = db.session.get(
            FileRecord,
            file_id,
        )

        if file_record is None:
            return jsonify({
                "error": "Файл не найден"
            }), 404

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "Ожидается JSON-объект"
            }), 400

        if "original_name" in data:
            new_name = data["original_name"]

            if (
                not isinstance(new_name, str)
                or not new_name.strip()
            ):
                return jsonify({
                    "error": "Название файла не должно быть пустым"
                }), 400

            file_record.original_name = new_name.strip()

        if "file_type" in data:
            new_type = data["file_type"]

            if not isinstance(new_type, str):
                return jsonify({
                    "error": "Тип файла должен быть строкой"
                }), 400

            file_record.file_type = new_type

        if "folder_id" in data:
            file_record.folder_id = data["folder_id"]

        db.session.commit()

        return jsonify({
            "message": "Метаданные обновлены",
            "file": {
                "id": file_record.id,
                "original_name": file_record.original_name,
                "file_type": file_record.file_type,
                "size": file_record.size,
                "folder_id": file_record.folder_id,
            },
        })

    @app.route(
        "/api/files/<int:file_id>",
        methods=["DELETE"],
    )
    def api_delete_file(file_id):
        file_record = db.session.get(
            FileRecord,
            file_id,
        )

        if file_record is None:
            return jsonify({
                "error": "Файл не найден"
            }), 404

        file_path = os.path.join(
            current_app.config["UPLOAD_FOLDER"],
            file_record.storage_name,
        )

        if os.path.exists(file_path):
            os.remove(file_path)

        db.session.execute(
            db.delete(db.Table("file_tags", db.metadata))
            .where(
                db.text("file_id = :file_id")
            ),
            {"file_id": file_id},
        )

        db.session.delete(file_record)
        db.session.commit()

        return jsonify({
            "message": "Файл и его запись удалены",
            "id": file_id,
        })
        
    @app.route(
        "/api/files/expert-recommendations",
        methods=["GET"],
    )
    
    @app.route("/api/files/recommendations", methods=["GET"])
    def api_expert_recommendations():
        """Получение рекомендаций экспертной системы."""

        files = FileRecord.query.order_by(
            FileRecord.created_at.desc()
        ).all()

        results = []

        for file_record in files:
            result = recommend_file_record(file_record)

            results.append({
                "id": file_record.id,
                "original_name": file_record.original_name,
                "size": file_record.size,
                "recommendation": result["recommendation"],
                "applied_rules": result["applied_rules"],
            })

        return jsonify({
            "count": len(results),
            "results": results,
        })
