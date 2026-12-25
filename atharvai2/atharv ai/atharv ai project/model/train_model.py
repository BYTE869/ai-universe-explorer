"""Train a real 3-class Galaxy Classifier (Spiral / Elliptical / Irregular).

Expected folder layout:
  data/
    elliptical/
    irregular/
    spiral/

Run:
  python model/train_model.py
"""

import json
import os
import sys

import numpy as np
import tensorflow as tf
from tensorflow.keras import applications, layers, models

DATA_DIR = "data"
MODEL_DIR = "model"
IMG_SIZE = (128, 128)
BATCH_SIZE = 16
EPOCHS = 18
SEED = 42


def build_model(num_classes: int) -> tf.keras.Model:
    """Transfer-learning CNN (MobileNetV2) for galaxy shape classification."""
    base = applications.MobileNetV2(
        input_shape=(*IMG_SIZE, 3),
        include_top=False,
        weights="imagenet",
    )
    base.trainable = False

    inputs = layers.Input(shape=(*IMG_SIZE, 3))
    x = layers.RandomFlip("horizontal_and_vertical")(inputs)
    x = layers.RandomRotation(0.25)(x)
    x = layers.RandomZoom(0.15)(x)
    x = applications.mobilenet_v2.preprocess_input(x)
    x = base(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(num_classes, activation="softmax")(x)
    return models.Model(inputs, outputs)


def compute_class_weights(train_ds: tf.data.Dataset, num_classes: int) -> dict[int, float]:
    labels = np.concatenate([y.numpy() for _, y in train_ds], axis=0)
    counts = np.bincount(labels, minlength=num_classes)
    total = counts.sum()
    return {i: float(total / (num_classes * max(c, 1))) for i, c in enumerate(counts)}


def main() -> None:
    expected = ["elliptical", "irregular", "spiral"]
    missing = [c for c in expected if not os.path.isdir(os.path.join(DATA_DIR, c))]
    if missing:
        print(f"Missing dataset folders inside '{DATA_DIR}/': {missing}")
        print("See README.md for public dataset links and setup steps.")
        sys.exit(1)

    train_ds = tf.keras.utils.image_dataset_from_directory(
        DATA_DIR,
        validation_split=0.2,
        subset="training",
        seed=SEED,
        image_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        DATA_DIR,
        validation_split=0.2,
        subset="validation",
        seed=SEED,
        image_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
    )

    class_names = train_ds.class_names
    weights = compute_class_weights(train_ds, len(class_names))
    print("Detected classes:", class_names)
    print("Balanced class weights:", {class_names[k]: round(v, 2) for k, v in weights.items()})

    model = build_model(len(class_names))
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=3e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )

    model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS, class_weight=weights)
    val_loss, val_acc = model.evaluate(val_ds, verbose=0)

    os.makedirs(MODEL_DIR, exist_ok=True)
    model_path = os.path.join(MODEL_DIR, "galaxy_classifier.keras")
    labels_path = os.path.join(MODEL_DIR, "class_names.json")
    model.save(model_path)
    with open(labels_path, "w", encoding="utf-8") as f:
        json.dump(class_names, f, indent=2)

    print(f"\nSaved model -> {model_path}")
    print(f"Saved labels -> {labels_path}")
    print(f"Real validation accuracy: {val_acc * 100:.2f}% (loss: {val_loss:.4f})")


if __name__ == "__main__":
    main()
