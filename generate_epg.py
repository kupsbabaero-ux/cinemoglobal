import datetime
import xml.etree.ElementTree as ET
from xml.dom import minidom

# Schedule data (Hour, Minute, Title)
WEEKDAY_SCHEDULE = [
    (0, 0, "Cinekwela"),
    (1, 0, "Cinesaya"),
    (3, 0, "Cineserye"),
    (4, 0, "Super Sine"),
    (6, 0, "Cinetakilya"),
    (8, 0, "Cinekomedya"),
    (10, 0, "Cinesaya"),
    (12, 0, "Cineastig"),
    (14, 0, "Cinekamao"),
    (16, 0, "Cinetawanan"),
    (18, 0, "Cinebarako"),
    (20, 0, "Cineserye"),
    (21, 0, "Cineaksyon"),
    (23, 0, "Cinekwela"),
]

SATURDAY_SCHEDULE = [
    (0, 0, "Cinekwela"),
    (1, 0, "Cinesaya"),
    (3, 0, "Super Sine"),
    (5, 0, "Cineuna"),
    (7, 0, "Cinesigaw"),
    (9, 0, "Cinekilig"),
    (11, 0, "Cinesaya"),
    (13, 0, "Cinematapang"),
    (15, 0, "Cinesiga"),
    (17, 0, "Super Sabado Sine"),
    (19, 0, "Dolphy Hari Ng Comedy"),
    (21, 0, "Cinematon"),
    (23, 0, "Cinekwela"),
]

SUNDAY_SCHEDULE = [
    (0, 0, "Cinekwela"),
    (1, 0, "Cinesaya"),
    (3, 0, "Super Sine"),
    (5, 0, "Cineuna"),
    (7, 0, "Cinesigaw"),
    (9, 0, "Cinekilig"),
    (11, 0, "Cinesaya"),
    (13, 0, "Alamat Ni Agimat"),
    (15, 0, "Cinesiga"),
    (17, 0, "Cinemo Box Office"),
    (19, 0, "Markang Daboy"),
    (21, 0, "Cinematon"),
    (23, 0, "Cinekwela"),
]

CHANNEL_ID = "cinemo.global"
CHANNEL_NAME = "CineMo Global"
TIMEZONE_OFFSET = "+0800"  # Philippine Standard Time


def get_schedule_for_day(weekday):
    # 0 = Monday ... 4 = Friday, 5 = Saturday, 6 = Sunday
    if weekday == 5:
        return SATURDAY_SCHEDULE
    elif weekday == 6:
        return SUNDAY_SCHEDULE
    return WEEKDAY_SCHEDULE


def generate_epg(days=7):
    tv = ET.Element("tv")
    tv.set("generator-info-name", "CineMo Global Auto EPG")

    # Channel definition
    channel = ET.SubElement(tv, "channel", id=CHANNEL_ID)
    display_name = ET.SubElement(channel, "display-name")
    display_name.text = CHANNEL_NAME

    # Start from today in PH time (UTC+8)
    ph_tz = datetime.timezone(datetime.timedelta(hours=8))
    today = datetime.datetime.now(ph_tz).date()

    for d in range(days):
        current_date = today + datetime.timedelta(days=d)
        schedule = get_schedule_for_day(current_date.weekday())

        for i, (hour, minute, title) in enumerate(schedule):
            start_dt = datetime.datetime(
                current_date.year, current_date.month, current_date.day, hour, minute
            )

            # End time is the start time of the next show, or 12:00 AM next day
            if i + 1 < len(schedule):
                next_hour, next_minute, _ = schedule[i + 1]
                stop_dt = datetime.datetime(
                    current_date.year, current_date.month, current_date.day, next_hour, next_minute
                )
            else:
                next_date = current_date + datetime.timedelta(days=1)
                stop_dt = datetime.datetime(
                    next_date.year, next_date.month, next_date.day, 0, 0
                )

            programme = ET.SubElement(
                tv,
                "programme",
                start=f"{start_dt.strftime('%Y%m%d%H%M%S')} {TIMEZONE_OFFSET}",
                stop=f"{stop_dt.strftime('%Y%m%d%H%M%S')} {TIMEZONE_OFFSET}",
                channel=CHANNEL_ID,
            )
            title_el = ET.SubElement(programme, "title", lang="en")
            title_el.text = title
            desc_el = ET.SubElement(programme, "desc", lang="en")
            desc_el.text = f"Watch {title} on {CHANNEL_NAME}."

    # Prettify XML
    raw_xml = ET.tostring(tv, encoding="utf-8")
    pretty_xml = minidom.parseString(raw_xml).toprettyxml(indent="  ", encoding="utf-8")

    with open("epg.xml", "wb") as f:
        f.write(pretty_xml)


if __name__ == "__main__":
    generate_epg(days=7)
