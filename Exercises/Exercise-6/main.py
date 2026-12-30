from pyspark.sql import SparkSession
import os
from read_file import read_csv_from_zip
from pyspark.sql.functions import (
    col,
    lit,
    to_timestamp,
    unix_timestamp,
    when,
    trim,
    lower,
    to_date,
    date_format,
    avg,
    count,
    row_number,
    max as spark_max,
    date_sub
)
from pyspark.sql.window import Window
import shutil
import glob



def main():
    if not os.path.exists('reports'):
        os.mkdir('reports')
    path1 = os.path.join("data","Divvy_Trips_2019_Q4.zip")
    path2 = os.path.join("data","Divvy_Trips_2020_Q1.zip")

    spark = SparkSession.builder.appName("Exercise6").enableHiveSupport().getOrCreate()

    csv_1 =  read_csv_from_zip(path1,spark=spark)
    csv_1_norm = csv_1.select(
    col("trip_id").cast("string").alias("trip_id"),
    col("bikeid").cast("string").alias("bike_id"),
    lit(None).cast("string").alias("rideable_type"),
    to_timestamp("start_time").alias("start_time"),
    to_timestamp("end_time").alias("end_time"),
    col("from_station_id").cast("string").alias("start_station_id"),
    trim(col("from_station_name")).alias("start_station_name"),
    col("to_station_id").cast("string").alias("end_station_id"),
    trim(col("to_station_name")).alias("end_station_name"),
    when(
        lower(trim(col("usertype"))) == "subscriber", "member"
    ).when(
        lower(trim(col("usertype"))) == "customer", "casual"
    ).otherwise(
        lower(trim(col("usertype")))
    ).alias("user_type"),
    col("gender").alias("gender"),
    col("birthyear").cast("int").alias("birth_year"),
    lit(None).cast("double").alias("start_lat"),
    lit(None).cast("double").alias("start_lng"),
    lit(None).cast("double").alias("end_lat"),
    lit(None).cast("double").alias("end_lng"),
    lit(2019).alias("source_year")
    )
    csv_1_norm = csv_1_norm.withColumn(
        "trip_duration",
       ( unix_timestamp("end_time") -
        unix_timestamp("start_time")).cast("double")
    )
    csv_1_norm.filter(
        (col("trip_duration") <= 0) |
         col("trip_duration").isNull()
         ).show()

    csv_2 = read_csv_from_zip(path2,spark=spark)
    csv_2_norm = csv_2.select(

    col("ride_id").cast("string").alias("trip_id"),

    lit(None).cast("string").alias("bike_id"),

    col("rideable_type").alias("rideable_type"),
    to_timestamp("started_at").alias("start_time"),
    to_timestamp("ended_at").alias("end_time"),
    col("start_station_id").cast("string").alias("start_station_id"),
    trim(col("start_station_name")).alias("start_station_name"),
    col("end_station_id").cast("string").alias("end_station_id"),
    trim(col("end_station_name")).alias("end_station_name"),
    lower(trim(col("member_casual"))).alias("user_type"),
    lit(None).cast("string").alias("gender"),
    lit(None).cast("int").alias("birth_year"),
    col("start_lat").cast("double").alias("start_lat"),
    col("start_lng").cast("double").alias("start_lng"),

    col("end_lat").cast("double").alias("end_lat"),
    col("end_lng").cast("double").alias("end_lng"),

    lit(2020).alias("source_year")
    )

    # Calculate duration from timestamps
    csv_2_norm = csv_2_norm.withColumn(
    "trip_duration",
    (
        unix_timestamp("end_time") -
        unix_timestamp("start_time")
    ).cast("double")
    )
    csv_1_and_2 = csv_1_norm.unionByName(csv_2_norm)
    csv_1_and_2 = csv_1_and_2.withColumn(
    "trip_date",
    to_date("start_time")
    )
    csv_1_and_2.show(10, truncate=False)
    csv_1_and_2.printSchema()
    
    q1 = csv_1_and_2 \
    .filter(col("trip_duration") > 0) \
    .groupBy("trip_date") \
    .agg(
        (avg("trip_duration") / 60)
        .alias("average_trip_duration_minutes")
    ) \
    .orderBy("trip_date")
    
    q2 = csv_1_and_2 \
    .filter(col("trip_date").isNotNull()) \
    .groupBy("trip_date") \
    .agg(
        count("trip_id").alias("total_trips")
    ) \
    .orderBy("trip_date")

    monthly_station_counts = csv_1_and_2 \
    .filter(
        col("start_station_name").isNotNull() &
        (trim(col("start_station_name")) != "")
    ) \
    .withColumn(
        "month",
        date_format("start_time", "yyyy-MM")
    ) \
    .groupBy(
        "month",
        "start_station_id",
        "start_station_name"
    ) \
    .agg(
        count("trip_id").alias("total_trips")
    )

    monthly_window = Window \
    .partitionBy("month") \
    .orderBy(
        col("total_trips").desc(),
        col("start_station_name").asc()
    )

    q3 = monthly_station_counts \
    .withColumn(
        "station_rank",
        row_number().over(monthly_window)
    ) \
    .filter(col("station_rank") == 1) \
    .drop("station_rank") \
    .orderBy("month")

    latest_date = csv_1_and_2 \
    .select(
        spark_max("trip_date").alias("latest_date")
    ) \
    .first()["latest_date"]

    last_14_days = csv_1_and_2.filter(
    (col("trip_date") >= date_sub(lit(latest_date), 13)) &
    (col("trip_date") <= lit(latest_date)))


    daily_station_counts = last_14_days \
    .filter(
        col("start_station_name").isNotNull() &
        (trim(col("start_station_name")) != "")
    ) \
    .groupBy(
        "trip_date",
        "start_station_id",
        "start_station_name"
    ) \
    .agg(
        count("trip_id").alias("total_trips")
    )


    daily_window = Window \
    .partitionBy("trip_date") \
    .orderBy(
        col("total_trips").desc(),
        col("start_station_name").asc()
    )

    q4 = daily_station_counts \
    .withColumn(
        "station_rank",
        row_number().over(daily_window)
    ) \
    .filter(col("station_rank") <= 3) \
    .orderBy("trip_date", "station_rank")

    export_report(q1, "question_1")
    export_report(q2, "question_2")
    export_report(q3, "question_3")
    export_report(q4, "question_4")

def export_report(df, filename):

    temp_path = os.path.join("reports", f"temp_{filename}")
    final_path = os.path.join("reports", f"{filename}.csv")

    if os.path.exists(temp_path):
        shutil.rmtree(temp_path)

    # Write a single CSV part
    df.coalesce(1) \
        .write \
        .mode("overwrite") \
        .option("header", True) \
        .csv(temp_path)

    # Find the generated CSV
    csv_file = glob.glob(
        os.path.join(temp_path, "part-*.csv")
    )[0]

    if os.path.exists(final_path):
        os.remove(final_path)

    shutil.move(csv_file, final_path)

    shutil.rmtree(temp_path)
    print(f"Report generated: {final_path}")



if __name__ == "__main__":
    main()
