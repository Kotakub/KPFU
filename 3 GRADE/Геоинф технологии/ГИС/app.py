import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import pyproj
import numpy as np


class GISApplication:
    def __init__(self, root):
        self.root = root
        self.root.title("ГИС")

        # Переменные для изображения
        self.image = None
        self.tk_image = None
        self.image_path = None
        self.original_image = None

        # Параметры отображения
        self.zoom_level = 1.0
        self.pan_offset_x = 0
        self.pan_offset_y = 0
        self.pan_start_x = 0
        self.pan_start_y = 0
        self.is_panning = False

        # Координирование
        self.reference_points = []
        self.calibration_points = []
        self.is_calibrating = False
        self.calibration_step = 0
        self.transformation_matrix = None

        # Системы координат
        self.crs_geo = pyproj.CRS.from_epsg(4326)
        self.crs_proj = pyproj.CRS.from_epsg(3857)
        self.transformer_to_proj = pyproj.Transformer.from_crs(
            self.crs_geo, self.crs_proj, always_xy=True
        )
        self.transformer_to_geo = pyproj.Transformer.from_crs(
            self.crs_proj, self.crs_geo, always_xy=True
        )

        # Рисование
        self.drawing = False
        self.current_shape = None
        self.shapes = []
        self.start_x = 0
        self.start_y = 0
        self.selected_tool = None
        self.shape_color = "red"

        # Создание интерфейса
        self.create_ui()
        self.create_coord_table()

    def create_coord_table(self):
        """Создает таблицу для отображения точек координирования"""
        table_frame = ttk.Frame(self.root)
        table_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

        headers = ["Точка", "X (экран)", "Y (экран)", "Долгота", "Широта"]
        for col, header in enumerate(headers):
            ttk.Label(
                table_frame, text=header, borderwidth=1, relief="solid", padding=3
            ).grid(row=0, column=col, sticky="nsew")

        self.point_labels = []
        for row in range(4):
            point_row = []
            ttk.Label(
                table_frame,
                text=f"Точка {row+1}",
                borderwidth=1,
                relief="solid",
                padding=3,
            ).grid(row=row + 1, column=0, sticky="nsew")

            for col in range(1, 5):
                lbl = ttk.Label(
                    table_frame, text="-", borderwidth=1, relief="solid", padding=3
                )
                lbl.grid(row=row + 1, column=col, sticky="nsew")
                point_row.append(lbl)

            self.point_labels.append(point_row)

        for col in range(5):
            table_frame.grid_columnconfigure(col, weight=1)

    def update_coord_table(self):
        """Обновляет данные в таблице координат"""
        for i, point in enumerate(self.calibration_points):
            if i >= 4:
                break

            self.point_labels[i][0].config(text=f"{point['screen_x']:.1f}")
            self.point_labels[i][1].config(text=f"{point['screen_y']:.1f}")

            if point["lon"] is not None:
                self.point_labels[i][2].config(text=f"{point['lon']:.6f}")
                self.point_labels[i][3].config(text=f"{point['lat']:.6f}")
            else:
                self.point_labels[i][2].config(text="-")
                self.point_labels[i][3].config(text="-")

    def create_ui(self):
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        toolbar = ttk.Frame(main_frame)
        toolbar.pack(side=tk.TOP, fill=tk.X)

        ttk.Button(toolbar, text="Открыть карту", command=self.open_image).pack(
            side=tk.LEFT, padx=2, pady=2
        )
        ttk.Button(toolbar, text="Увеличить", command=lambda: self.zoom(1.2)).pack(
            side=tk.LEFT, padx=2, pady=2
        )
        ttk.Button(toolbar, text="Уменьшить", command=lambda: self.zoom(0.8)).pack(
            side=tk.LEFT, padx=2, pady=2
        )
        ttk.Button(toolbar, text="Сброс", command=self.reset_view).pack(
            side=tk.LEFT, padx=2, pady=2
        )

        ttk.Button(
            toolbar, text="Координировать (4 точки)", command=self.start_calibration
        ).pack(side=tk.LEFT, padx=5, pady=2)
        ttk.Button(
            toolbar, text="Отменить координирование", command=self.cancel_calibration
        ).pack(side=tk.LEFT, padx=2, pady=2)

        ttk.Label(toolbar, text="Инструменты:").pack(side=tk.LEFT, padx=5, pady=2)
        ttk.Button(
            toolbar, text="Линия", command=lambda: self.select_tool("line")
        ).pack(side=tk.LEFT, padx=2, pady=2)
        ttk.Button(
            toolbar, text="Прямоугольник", command=lambda: self.select_tool("rectangle")
        ).pack(side=tk.LEFT, padx=2, pady=2)
        ttk.Button(
            toolbar, text="Полигон", command=lambda: self.select_tool("polygon")
        ).pack(side=tk.LEFT, padx=2, pady=2)
        ttk.Button(
            toolbar, text="Эллипс", command=lambda: self.select_tool("ellipse")
        ).pack(side=tk.LEFT, padx=2, pady=2)
        ttk.Button(toolbar, text="Очистить", command=self.clear_shapes).pack(
            side=tk.LEFT, padx=2, pady=2
        )

        self.canvas = tk.Canvas(main_frame, bg="white", cursor="cross")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        info_frame = ttk.Frame(main_frame, width=300)
        info_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)

        self.calib_frame = ttk.LabelFrame(info_frame, text="Координирование", padding=5)
        self.calib_frame.pack(fill=tk.X, pady=5)

        self.calib_label = ttk.Label(
            self.calib_frame,
            text="Выберите 4 точки на карте и укажите их координаты",
        )
        self.calib_label.pack(pady=5)

        ttk.Label(self.calib_frame, text="Долгота:").pack(anchor=tk.W)
        self.lon_entry = ttk.Entry(self.calib_frame)
        self.lon_entry.pack(fill=tk.X, pady=2)

        ttk.Label(self.calib_frame, text="Широта:").pack(anchor=tk.W)
        self.lat_entry = ttk.Entry(self.calib_frame)
        self.lat_entry.pack(fill=tk.X, pady=2)

        ttk.Button(
            self.calib_frame, text="Добавить точку", command=self.add_calibration_point
        ).pack(pady=5)

        coord_frame = ttk.LabelFrame(info_frame, text="Текущие координаты", padding=5)
        coord_frame.pack(fill=tk.X, pady=5)

        self.coord_label = ttk.Label(
            coord_frame, text="Долгота: -\nШирота: -\nX: -\nY: -"
        )
        self.coord_label.pack()

        self.canvas.bind("<ButtonPress-2>", self.start_pan)
        self.canvas.bind("<B2-Motion>", self.on_pan)
        self.canvas.bind("<ButtonRelease-2>", self.end_pan)

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Motion>", self.update_coords)
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)

    def start_pan(self, event):
        if not self.image:
            return
        self.is_panning = True
        self.pan_start_x = event.x
        self.pan_start_y = event.y
        self.canvas.config(cursor="fleur")

    def on_pan(self, event):
        if not self.image or not self.is_panning:
            return

        dx = event.x - self.pan_start_x
        dy = event.y - self.pan_start_y

        self.pan_offset_x += dx
        self.pan_offset_y += dy

        self.canvas.move("all", dx, dy)

        self.pan_start_x = event.x
        self.pan_start_y = event.y

    def end_pan(self, event):
        self.is_panning = False
        self.canvas.config(cursor="cross")

    def start_calibration(self):
        if not self.image:
            messagebox.showerror("Ошибка", "Сначала загрузите карту")
            return

        self.is_calibrating = True
        self.calibration_step = 0
        self.calibration_points = []

        for i in range(4):
            self.calibration_points.append(
                {
                    "screen_x": 0,
                    "screen_y": 0,
                    "lon": None,
                    "lat": None,
                    "x": None,
                    "y": None,
                    "canvas_id": None,
                    "text_id": None,
                }
            )

        self.update_coord_table()
        self.calib_label.config(text="Выберите точку 1/4 на карте")
        messagebox.showinfo(
            "Координирование",
            "Выберите 4 точки на карте и укажите их координаты",
        )

    def cancel_calibration(self):
        self.is_calibrating = False
        self.calibration_step = 0

        for point in self.calibration_points:
            if point["canvas_id"]:
                self.canvas.delete(point["canvas_id"])
            if point["text_id"]:
                self.canvas.delete(point["text_id"])

        self.calibration_points = []

        for i in range(4):
            self.point_labels[i][0].config(text="-")
            self.point_labels[i][1].config(text="-")
            self.point_labels[i][2].config(text="-")
            self.point_labels[i][3].config(text="-")

        self.calib_label.config(
            text="Выберите 4 точки на карте и укажите их координаты"
        )

        self.redraw_image()

    def add_calibration_point(self):
        try:
            lon = float(self.lon_entry.get())
            lat = float(self.lat_entry.get())

            if not (-180 <= lon <= 180) or not (-90 <= lat <= 90):
                raise ValueError("Недопустимые координаты")

            point = self.calibration_points[self.calibration_step]
            point.update({"lon": lon, "lat": lat, "x": None, "y": None})

            point["x"], point["y"] = self.transformer_to_proj.transform(lon, lat)

            if point["canvas_id"]:
                self.canvas.itemconfig(point["canvas_id"], fill="blue", outline="white")

            self.calibration_step += 1
            self.update_coord_table()

            if self.calibration_step < 4:
                self.calib_label.config(
                    text=f"Выберите точку {self.calibration_step+1}/4 на карте"
                )
                next_point = self.calibration_points[self.calibration_step]
                if next_point["canvas_id"]:
                    self.canvas.itemconfig(
                        next_point["canvas_id"], fill="green", outline="white"
                    )
            else:
                self.finish_calibration()

            self.lon_entry.delete(0, tk.END)
            self.lat_entry.delete(0, tk.END)

        except Exception as e:
            messagebox.showerror("Ошибка", f"Неверные координаты: {str(e)}")

    def finish_calibration(self):
        try:
            if len(self.calibration_points) != 4:
                raise ValueError("Нужно ровно 4 точки")

            for point in self.calibration_points:
                if point["canvas_id"]:
                    self.canvas.itemconfig(
                        point["canvas_id"], fill="blue", outline="white"
                    )
                if point["text_id"]:
                    self.canvas.itemconfig(point["text_id"], fill="blue")

            screen_points = []
            geo_points = []

            for point in self.calibration_points:
                screen_points.append([point["screen_x"], point["screen_y"], 1])
                geo_points.append([point["lon"], point["lat"]])

            A = np.array(screen_points)
            b_lon = np.array([p[0] for p in geo_points])
            x_lon, _, _, _ = np.linalg.lstsq(A, b_lon, rcond=None)

            b_lat = np.array([p[1] for p in geo_points])
            x_lat, _, _, _ = np.linalg.lstsq(A, b_lat, rcond=None)

            self.transformation_matrix = {"lon": x_lon, "lat": x_lat}

            self.is_calibrating = False
            messagebox.showinfo("Успех", "Координирование завершено успешно!")
            self.calib_label.config(text="Координирование завершено")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка координирования: {str(e)}")
            self.cancel_calibration()

    def screen_to_geo(self, screen_x, screen_y):
        if self.transformation_matrix:
            x = screen_x - self.pan_offset_x
            y = screen_y - self.pan_offset_y

            lon = (
                self.transformation_matrix["lon"][0] * x
                + self.transformation_matrix["lon"][1] * y
                + self.transformation_matrix["lon"][2]
            )

            lat = (
                self.transformation_matrix["lat"][0] * x
                + self.transformation_matrix["lat"][1] * y
                + self.transformation_matrix["lat"][2]
            )

            return lon, lat
        else:
            if not hasattr(self, "original_image"):
                return None, None

            img_width, img_height = self.original_image.size
            x = (screen_x - self.pan_offset_x) / self.zoom_level
            y = (screen_y - self.pan_offset_y) / self.zoom_level

            if not (0 <= x <= img_width and 0 <= y <= img_height):
                return None, None

            lon = 30.0 + (x / img_width) * 10.0
            lat = 50.0 + (y / img_height) * 10.0

            return lon, lat

    def screen_to_proj(self, screen_x, screen_y):
        lon, lat = self.screen_to_geo(screen_x, screen_y)
        if lon is None or lat is None:
            return None, None

        x, y = self.transformer_to_proj.transform(lon, lat)
        return x, y

    def update_coords(self, event):
        screen_x, screen_y = event.x, event.y
        lon, lat = self.screen_to_geo(screen_x, screen_y)
        proj_x, proj_y = self.screen_to_proj(screen_x, screen_y)

        if None in (lon, lat, proj_x, proj_y):
            return

        coord_text = (
            f"Долгота: {lon:.6f}\n"
            f"Широта: {lat:.6f}\n"
            f"X (проекция): {proj_x:.2f}\n"
            f"Y (проекция): {proj_y:.2f}\n"
            f"Экранные: {screen_x}, {screen_y}"
        )

        self.coord_label.config(text=coord_text)

    def open_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.gif")]
        )
        if file_path:
            self.image_path = file_path
            self.load_image(file_path)

    def load_image(self, path):
        try:
            self.original_image = Image.open(path)
            self.image = self.original_image.copy()
            self.tk_image = ImageTk.PhotoImage(self.image)

            self.transformation_matrix = None
            self.calibration_points = []
            self.is_calibrating = False
            self.calibration_step = 0

            self.canvas.delete("all")
            self.image_on_canvas = self.canvas.create_image(
                0, 0, anchor=tk.NW, image=self.tk_image
            )

            self.zoom_level = 1.0
            self.pan_offset_x = 0
            self.pan_offset_y = 0

        except Exception as e:
            messagebox.showerror(
                "Ошибка", f"Не удалось загрузить изображение: {str(e)}"
            )

    def zoom(self, factor):
        if not self.image:
            return

        self.zoom_level *= factor

        width, height = self.original_image.size
        new_width = int(width * self.zoom_level)
        new_height = int(height * self.zoom_level)

        self.image = self.original_image.resize((new_width, new_height), Image.LANCZOS)
        self.tk_image = ImageTk.PhotoImage(self.image)

        self.canvas.delete("all")
        self.image_on_canvas = self.canvas.create_image(
            self.pan_offset_x, self.pan_offset_y, anchor=tk.NW, image=self.tk_image
        )

        self.redraw_shapes()
        self.redraw_calibration_points()

    def reset_view(self):
        if not self.image:
            return

        self.zoom_level = 1.0
        self.pan_offset_x = 0
        self.pan_offset_y = 0

        self.image = self.original_image.copy()
        self.tk_image = ImageTk.PhotoImage(self.image)

        self.canvas.delete("all")
        self.image_on_canvas = self.canvas.create_image(
            0, 0, anchor=tk.NW, image=self.tk_image
        )
        self.redraw_shapes()
        self.redraw_calibration_points()

    def on_press(self, event):
        if not self.image:
            return

        if self.is_calibrating and self.calibration_step < 4:
            point = self.calibration_points[self.calibration_step]

            if point["canvas_id"]:
                self.canvas.delete(point["canvas_id"])
                self.canvas.delete(point["text_id"])

            point.update(
                {
                    "screen_x": (event.x - self.pan_offset_x) / self.zoom_level,
                    "screen_y": (event.y - self.pan_offset_y) / self.zoom_level,
                    "canvas_id": None,
                    "text_id": None,
                }
            )

            x, y = event.x, event.y
            point["canvas_id"] = self.canvas.create_oval(
                x - 5,
                y - 5,
                x + 5,
                y + 5,
                fill="green",
                outline="white",
                tags="calibration_point",
            )

            point["text_id"] = self.canvas.create_text(
                x + 10,
                y + 10,
                text=str(self.calibration_step + 1),
                fill="green",
                tags="calibration_point",
            )

            self.update_coord_table()
            messagebox.showinfo(
                "Координирование",
                f"Введите координаты для точки {self.calibration_step+1}/4",
            )
        elif self.selected_tool and not self.is_calibrating:
            self.drawing = True
            self.start_x = event.x
            self.start_y = event.y

            if self.selected_tool == "polygon":
                if not self.current_shape:
                    lon, lat = self.screen_to_geo(event.x, event.y)
                    proj_x, proj_y = self.screen_to_proj(event.x, event.y)

                    self.current_shape = {
                        "type": "polygon",
                        "geo_points": [(lon, lat)],
                        "proj_points": [(proj_x, proj_y)],
                        "screen_points": [
                            (event.x - self.pan_offset_x, event.y - self.pan_offset_y)
                        ],
                        "canvas_ids": [
                            self.canvas.create_oval(
                                event.x - 2,
                                event.y - 2,
                                event.x + 2,
                                event.y + 2,
                                fill=self.shape_color,
                            )
                        ],
                    }

    def on_drag(self, event):
        if not self.image or not self.drawing or not self.selected_tool:
            return

        if self.selected_tool == "polygon":
            return

        self.canvas.delete("temp")

        if self.selected_tool == "line":
            self.canvas.create_line(
                self.start_x,
                self.start_y,
                event.x,
                event.y,
                fill=self.shape_color,
                tags="temp",
            )
        elif self.selected_tool == "rectangle":
            self.canvas.create_rectangle(
                self.start_x,
                self.start_y,
                event.x,
                event.y,
                outline=self.shape_color,
                tags="temp",
            )
        elif self.selected_tool == "ellipse":
            self.canvas.create_oval(
                self.start_x,
                self.start_y,
                event.x,
                event.y,
                outline=self.shape_color,
                tags="temp",
            )

    def on_release(self, event):
        if not self.image or not self.drawing:
            return

        if self.selected_tool == "polygon":
            lon, lat = self.screen_to_geo(event.x, event.y)
            proj_x, proj_y = self.screen_to_proj(event.x, event.y)

            last_point = self.current_shape["screen_points"][-1]
            last_x = last_point[0] * self.zoom_level + self.pan_offset_x
            last_y = last_point[1] * self.zoom_level + self.pan_offset_y

            self.current_shape["canvas_ids"].append(
                self.canvas.create_line(
                    last_x, last_y, event.x, event.y, fill=self.shape_color
                )
            )

            self.current_shape["canvas_ids"].append(
                self.canvas.create_oval(
                    event.x - 2,
                    event.y - 2,
                    event.x + 2,
                    event.y + 2,
                    fill=self.shape_color,
                )
            )

            self.current_shape["geo_points"].append((lon, lat))
            self.current_shape["proj_points"].append((proj_x, proj_y))
            self.current_shape["screen_points"].append(
                (event.x - self.pan_offset_x, event.y - self.pan_offset_y)
            )
        else:
            self.canvas.delete("temp")

            shape = {
                "type": self.selected_tool,
                "geo_coords": (
                    *self.screen_to_geo(self.start_x, self.start_y),
                    *self.screen_to_geo(event.x, event.y),
                ),
                "proj_coords": (
                    *self.screen_to_proj(self.start_x, self.start_y),
                    *self.screen_to_proj(event.x, event.y),
                ),
                "screen_coords": (
                    self.start_x - self.pan_offset_x,
                    self.start_y - self.pan_offset_y,
                    event.x - self.pan_offset_x,
                    event.y - self.pan_offset_y,
                ),
                "color": self.shape_color,
                "canvas_id": None,
            }

            if self.selected_tool == "line":
                shape["canvas_id"] = self.canvas.create_line(
                    self.start_x, self.start_y, event.x, event.y, fill=shape["color"]
                )
            elif self.selected_tool == "rectangle":
                shape["canvas_id"] = self.canvas.create_rectangle(
                    self.start_x, self.start_y, event.x, event.y, outline=shape["color"]
                )
            elif self.selected_tool == "ellipse":
                shape["canvas_id"] = self.canvas.create_oval(
                    self.start_x, self.start_y, event.x, event.y, outline=shape["color"]
                )

            self.shapes.append(shape)

        self.drawing = False

    def redraw_shapes(self):
        for shape in self.shapes:
            x1 = shape["screen_coords"][0] * self.zoom_level + self.pan_offset_x
            y1 = shape["screen_coords"][1] * self.zoom_level + self.pan_offset_y
            x2 = shape["screen_coords"][2] * self.zoom_level + self.pan_offset_x
            y2 = shape["screen_coords"][3] * self.zoom_level + self.pan_offset_y

            if shape["type"] == "line":
                id = self.canvas.create_line(x1, y1, x2, y2, fill=shape["color"])
            elif shape["type"] == "rectangle":
                id = self.canvas.create_rectangle(
                    x1, y1, x2, y2, outline=shape["color"]
                )
            elif shape["type"] == "ellipse":
                id = self.canvas.create_oval(x1, y1, x2, y2, outline=shape["color"])

            shape["canvas_id"] = id

        if self.current_shape and self.current_shape["type"] == "polygon":
            for id in self.current_shape["canvas_ids"]:
                self.canvas.delete(id)

            self.current_shape["canvas_ids"] = []
            points = self.current_shape["screen_points"]

            if len(points) > 1:
                for i in range(len(points) - 1):
                    x1 = points[i][0] * self.zoom_level + self.pan_offset_x
                    y1 = points[i][1] * self.zoom_level + self.pan_offset_y
                    x2 = points[i + 1][0] * self.zoom_level + self.pan_offset_x
                    y2 = points[i + 1][1] * self.zoom_level + self.pan_offset_y

                    id = self.canvas.create_line(x1, y1, x2, y2, fill=self.shape_color)
                    self.current_shape["canvas_ids"].append(id)

            for point in points:
                x = point[0] * self.zoom_level + self.pan_offset_x
                y = point[1] * self.zoom_level + self.pan_offset_y
                id = self.canvas.create_oval(
                    x - 2, y - 2, x + 2, y + 2, fill=self.shape_color
                )
                self.current_shape["canvas_ids"].append(id)

    def redraw_calibration_points(self):
        for i, point in enumerate(self.calibration_points):
            x = point["screen_x"] * self.zoom_level + self.pan_offset_x
            y = point["screen_y"] * self.zoom_level + self.pan_offset_y

            if point["canvas_id"]:
                self.canvas.delete(point["canvas_id"])
                self.canvas.delete(point["text_id"])

            if point["lon"] is not None:
                color = "blue"
            elif i == self.calibration_step and self.is_calibrating:
                color = "green"
            else:
                color = "gray"

            point["canvas_id"] = self.canvas.create_oval(
                x - 5,
                y - 5,
                x + 5,
                y + 5,
                fill=color,
                outline="white",
                tags="calibration_point",
            )

            point["text_id"] = self.canvas.create_text(
                x + 10, y + 10, text=str(i + 1), fill=color, tags="calibration_point"
            )

    def select_tool(self, tool):
        self.selected_tool = tool
        if tool != "polygon":
            self.current_shape = None

    def clear_shapes(self):
        self.shapes = []
        self.current_shape = None
        self.redraw_image()

    def redraw_image(self):
        if self.image:
            self.canvas.delete("all")
            self.image_on_canvas = self.canvas.create_image(
                self.pan_offset_x, self.pan_offset_y, anchor=tk.NW, image=self.tk_image
            )
            self.redraw_shapes()
            self.redraw_calibration_points()

    def on_mousewheel(self, event):
        if event.delta > 0:
            self.zoom(1.1)
        else:
            self.zoom(0.9)


if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("1000x700")
    app = GISApplication(root)
    root.mainloop()
