> **Yuklash davom etmoqda.** Model fayllari hali to‘liq joylanmagan.

# Tarjima · O‘zbekcha ↔ English

O‘zbek lotin yozuvi (`uzn_Latn`) va ingliz tili (`eng_Latn`) orasida ikki tomonga tarjima qiladigan ixcham model. Tarjima ilovasidagi ushbu nusxa CPU’da 4 ta oqim bilan ishlaydi. Fayllar va kutubxonalar o‘rnatilgach, tarjima internet talab qilmaydi.

[OvozifyLabs modelini](https://huggingface.co/OvozifyLabs/nllb-200-uz-en-v1) CTranslate2 INT8 formatiga o‘tkazdik. Ikkita til kodini saqlab, umumiy lug‘atni 256 204 tadan 151 804 ta elementgacha qisqartirdik. Mos vaznlar va masshtablar ham qisqartirildi. Qo‘shimcha o‘qitish bo‘lmadi.

| Tarkib | Hajm |
| --- | ---: |
| To‘liq lug‘atli INT8 model | 628,77 MB |
| Bu repodagi INT8 model | 516,98 MB |
| Model va asl SentencePiece tokenizatori birga | 521,83 MB |

## Ishga tushirish

Git LFS va Python kerak. Windows’da Python 3.12 bilan sinalgan.

```powershell
git lfs install
git clone https://github.com/khusinboev/tarjima-uz-en-int8.git
cd tarjima-uz-en-int8
git lfs pull
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe translate.py --check
.\.venv\Scripts\python.exe translate.py --source uz "Men Toshkentda yashayman."
.\.venv\Scripts\python.exe translate.py --source en "I live in Tashkent."
```

`--check` modelning to‘rtta faylini [SHA256SUMS](SHA256SUMS) bilan solishtiradi. `--source` kirish tilini belgilaydi. Ikkinchi til avtomatik tanlanadi.

Ko‘p so‘rovda modelni bir marta yuklab, qayta ishlating.

```python
from fast_translation import load

translate = load()
print(translate("Men Toshkentda yashayman.", "uz"))  # I live in Tashkent.
print(translate("I live in Tashkent.", "en"))  # Men Toshkent shahrida yashayman.
```

## Sinov natijalari

AMD Ryzen 7 7445HS, 4 ta CPU oqimi, model oldindan yuklangan. Alohida 30 juft gap har ikki yo‘nalishda sinovdan o‘tkazildi. chrF tarjimaning namunaviy matnga belgilar bo‘yicha yaqinligini o‘lchaydi. Apostrof variantlari bir xillashtirildi.

| Yo‘nalish | Bir gap uchun median vaqt | chrF |
| --- | ---: | ---: |
| O‘zbekcha → inglizcha | 0,397 s | 80,18 |
| Inglizcha → o‘zbekcha | 0,523 s | 82,77 |

Loyihadagi avvalgi 130 juft gaplik tekshiruvda ixcham va to‘liq lug‘atli INT8 nusxalar 260 ta tarjimaning barchasida bir xil matn qaytargan. Bu sinov faqat shu misollarda ixchamlashtirish ta’sirini ko‘rsatadi. Ikkala nusxa ham xato qilishi mumkin.

**Cheklovlar.** Bir so‘rovga 254 tagacha SentencePiece bo‘lagi sig‘adi. Uzun matnni gaplarga ajrating. Kirill, aralash yozuvlar va noodatiy ismlarda sifat pasayishi mumkin.

Modelning kelib chiqishi va notijorat foydalanish shartlari [NOTICE.md](NOTICE.md) faylida.
