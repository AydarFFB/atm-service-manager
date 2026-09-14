from openpyxl import Workbook


HEADERS = [
    "ID",
    "Bank",
    "Model",
    "SN",
    "TID",
    "Tuman",
    "Manzil",
    "Kenglik (lat)",
    "Uzunlik (lng)",
    "IP",
    "Port",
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
                atm.bank.name,
                atm.model,
                atm.serial_number,
                atm.tid,
                atm.district,
                atm.address,
                atm.latitude,
                atm.longitude,
                atm.ip_address,
                atm.port,
            ]
        )

    return workbook
