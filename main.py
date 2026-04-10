from backend import Data


def main():
    data = Data()
    try:
        data.create_tables()
        print("Tables created successfully!")
    except Exception as e:
        print(f"Error creating tables: {e}")
    finally:
        data.close()


if __name__ == "__main__":
    main()
