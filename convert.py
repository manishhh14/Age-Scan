import tensorflow as tf

model = tf.keras.models.load_model("bone_age_model.keras", compile=False)

model.save("bone_age_model_tf.h5")

print("Converted successfully!")
