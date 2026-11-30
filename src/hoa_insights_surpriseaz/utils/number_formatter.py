import re


def format_apn(apn: str) -> str:
    """
    Function formats Assessor Parcel Number (APN) response from API.

    Args:
        apn (str):

    Returns:
        str:

    Example:
        "50911455" -> "509-11-455"
    """
    apn: str = re.sub(r"(\d{3})(\d{2})(\d{3})", r"\1-\2-\3", apn)

    return apn


def format_phone_number(consumed_phone_num: str) -> str:
    """
    Function formats phone number field response from API.

    Args:
        consumed_phone_num (str):

    Returns:
        formatted str:

    Example:
        "1234567890" -> "(123) 456-7890"
        "" -> "(999) 999-9999"
    """
    if consumed_phone_num == "~~~~~~~~~~" or consumed_phone_num is None:
        num: str = "9999999999"

    num: str = re.sub(r"(\d{3})(\d{3})(\d{4})", r"(\1) \2-\3", consumed_phone_num)

    return num


def format_price(consumed_price: int) -> str:
    """
    Function formats integer sales prices for reports.

    Args:
        consumed_price (int):

    Returns:
        str: formatted str

    Example:
        534650 -> $534,650
    """
    price = int(consumed_price)
    return f"${price:,}"
