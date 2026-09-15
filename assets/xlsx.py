from openpyxl import Workbook


HEADERS = [
    "ID",
    "Region",
    "Bank",
    "Model",
    "SN",
    "TID",
    "Tuman",
    "Manzil",
    "Kenglik (lat)",
    "Uzunlik (lng)",
    "IP-адрес",
    "Маска подсети",
    "Основной шлюз",
    "Port",
    "Install date",
    "Status",
    "Comment",
]


def export_atms(atms):
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "ATMs"

    worksheet.append(HEADERS)

    for atm in atms:
        worksheet.append(
            [
                atm.id,
                atm.region.name,
                atm.bank.name,
                atm.model,
                atm.serial_number,
                atm.tid,
                atm.district,
                atm.address,
                atm.latitude,
                atm.longitude,
                atm.ip_address,
                atm.subnet_mask,
                atm.gateway,
                atm.port,
                atm.install_date,
                atm.status,
                atm.comment,
            ]
        )

    return workbook
