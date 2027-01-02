from pyspark.sql import SparkSession
import pyspark.sql.functions as F
import os
from pyspark.sql.window import Window
from read_file import read_file


def main():

    spark = SparkSession.builder.appName("Exercise7").enableHiveSupport().getOrCreate()
    path1 = os.path.join("data", "hard-drive-2022-01-01-failures.csv.zip")

    pandas_csv = read_file(path1)
    spark_df = spark.createDataFrame(pandas_csv)
    print("Spark Data : ", spark_df.show(5))
    spark_df = spark_df.withColumn("source_file", F.lit(path1))
    spark_df = spark_df.withColumn("file_date",
                                    F.to_date(
                                    F.regexp_extract(
                                    F.col("source_file"), 
                                    r"(\d{4}-\d{2}-\d{2})", 1), 
                                    1 ))
    spark_df = spark_df.withColumn("brand",
                                   F.when(
                                       F.col("model").contains(" "),
                                       F.split(F.col("model"), " ").getItem(0)
                                   ).otherwise("unknown"))
    spark_df = add_storage_ranking(spark_df)
    spark_df.select(
        "model",
        "capacity_bytes",
        "storage_ranking"
        ).show(20)
    spark_df = spark_df.withColumn(
        "primary_key",
        F.hash(
        F.col("date"),
        F.col("serial_number")
    ))
    spark_df.show(10, truncate=False)

   


def add_storage_ranking(df):

    # 1. Create secondary DataFrame
    models_df = df.select(
        "model",
        "capacity_bytes"
    ).distinct()

    # 2. Define ranking window
    window_spec = Window.orderBy(
        F.col("capacity_bytes").desc()
    )

    # 3. Add ranking
    models_df = models_df.withColumn(
        "storage_ranking",
        F.dense_rank().over(window_spec)
    )

    # 4. Join ranking to original DataFrame
    df = df.join(
        models_df.select("model", "storage_ranking"),
        on="model",
        how="left"
    )

    return df

    


if __name__ == "__main__":
    main()
