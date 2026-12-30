import zipfile



def read_csv_from_zip(zip_path,spark):

    with zipfile.ZipFile(zip_path,'r') as archive :

        csv_file = archive.namelist()[0]

        with archive.open(csv_file) as file:
            csv_content = file.read().decode("utf-8-sig")

        return spark.read \
               .option("header",True) \
               .option("inferSchem",True) \
               .csv(spark.sparkContext.parallelize(
                   csv_content.splitlines()
               ))    