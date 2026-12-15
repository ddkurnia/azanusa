/**
 * Kumpulan doa harian pilihan — teks Arab standar yang umum digunakan
 * (sumber: Al-Qur'an & As-Sunnah, konten domain publik keagamaan).
 * Nomor hadits diberikan hanya untuk riwayat yang penomorannya umum
 * (Darussalam/sunnah.com) dan terkenal.
 */

export interface DuaItem {
  id: string;
  judul: string;
  waktu: string;
  arab: string;
  latin: string;
  arti: string;
  /** Sumber: QS. atau HR. (dibayar hanya bila terverifikasi) */
  sumber?: string;
}

export const DUA_HARIAN: DuaItem[] = [
  // ===== Pagi & Petang =====
  {
    id: "sayyidul-istighfar",
    judul: "Sayyidul Istighfar (Raja Istighfar)",
    waktu: "Pagi & Petang",
    arab:
      "اللَّهُمَّ أَنْتَ رَبِّي لَا إِلَٰهَ إِلَّا أَنْتَ خَلَقْتَنِي وَأَنَا عَبْدُكَ وَأَنَا عَلَى عَهْدِكَ وَوَعْدِكَ مَا اسْتَطَعْتُ أَعُوذُ بِكَ مِنْ شَرِّ مَا صَنَعْتُ أَبُوءُ لَكَ بِنِعْمَتِكَ عَلَيَّ وَأَبُوءُ بِذَنْبِي فَاغْفِرْ لِي فَإِنَّهُ لَا يَغْفِرُ الذُّنُوبَ إِلَّا أَنْتَ",
    latin:
      "Allahumma anta rabbi laa ilaaha illaa anta, khalaqtanii wa ana 'abduka, wa ana 'alaa 'ahdika wa wa'dika mash-stath'tu, a'uudzu bika min syarri maa shana'tu, abuu'u laka bini'matika 'alayya, wa abuu'u bidzambii, faghfirlii fa-innahu laa yaghfirudz-dzunuuba illaa anta",
    arti:
      "Ya Allah, Engkau Tuhanku, tiada tuhan selain Engkau. Engkau menciptakanku dan aku hamba-Mu; aku berada di atas perjanjian-Mu sedapat mungkin. Aku berlindung kepada-Mu dari keburukan perbuatanku. Aku mengakui nikmat-Mu atasku dan mengakui dosaku, maka ampunilah aku — sesungguhnya tiada yang mengampuni dosa selain Engkau.",
    sumber: "HR. Bukhari no. 6306",
  },
  {
    id: "perlindungan-nama-allah",
    judul: "Dzikir Perlindungan Pagi & Petang",
    waktu: "Pagi & Petang",
    arab:
      "بِسْمِ اللَّهِ الَّذِي لَا يَضُرُّ مَعَ اسْمِهِ شَيْءٌ فِي الْأَرْضِ وَلَا فِي السَّمَاءِ وَهُوَ السَّمِيعُ الْعَلِيمُ",
    latin:
      "Bismillaahilladzii laa yadhurru ma'asmihi syai'un fil-ardhi wa laa fis-samaa', wa huwas-sami'ul-'aliim (dibaca 3 kali)",
    arti:
      "Dengan nama Allah yang bersama nama-Nya tidak ada satu pun di bumi dan di langit yang dapat mencelakakan; dan Dia Maha Mendengar lagi Maha Mengetahui.",
    sumber: "HR. Abu Dawud no. 5088; Tirmidzi no. 3388 (sahih)",
  },

  // ===== Pagi =====
  {
    id: "bangun-tidur",
    judul: "Doa Bangun Tidur",
    waktu: "Pagi",
    arab:
      "الْحَمْدُ لِلَّهِ الَّذِي أَحْيَانَا بَعْدَ مَا أَمَاتَنَا وَإِلَيْهِ النُّشُورُ",
    latin:
      "Alhamdulillahilladzi ahyaana ba'da maa amaathana wa ilaihin nusyuur",
    arti:
      "Segala puji bagi Allah yang menghidupkan kami setelah mematikan kami, dan kepada-Nya kami dibangkitkan.",
    sumber: "HR. Bukhari no. 6312; Muslim no. 2711",
  },

  // ===== Malam =====
  {
    id: "sebelum-tidur",
    judul: "Doa Sebelum Tidur",
    waktu: "Malam",
    arab: "بِاسْمِكَ اللَّهُمَّ أَمُوتُ وَأَحْيَا",
    latin: "Bismika Allahumma amutu wa ahya",
    arti: "Dengan nama-Mu ya Allah, aku mati dan aku hidup.",
    sumber: "HR. Bukhari no. 6324",
  },
  {
    id: "terbangun-malam",
    judul: "Doa Terbangun di Malam Hari",
    waktu: "Malam",
    arab:
      "لَا إِلَٰهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ الْحَمْدُ لِلَّهِ وَسُبْحَانَ اللَّهِ وَلَا إِلَٰهَ إِلَّا اللَّهُ وَاللَّهُ أَكْبَرُ وَلَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ اللَّهُمَّ اغْفِرْ لِي",
    latin:
      "Laa ilaaha illallaahu wahdahu laa syariika lah, lahul mulku wa lahul hamdu wa huwa 'alaa kulli syai'in qadiir, alhamdulillah was-subhaanallaah wa laa ilaaha illallaah wallaahu akbar, wa laa haula wa laa quwwata illaa billaah, Allahummaghfir lii",
    arti:
      "Tiada tuhan selain Allah semata, tiada sekutu bagi-Nya; bagi-Nya kerajaan dan puji; Dia Maha Kuasa atas segala sesuatu. Segala puji bagi Allah, Maha suci Allah, tiada tuhan selain Allah, Allah Maha Besar; tiada daya dan kekuatan kecuali dengan pertolongan Allah. Ya Allah, ampunilah aku.",
    sumber: "HR. Bukhari no. 1154",
  },

  // ===== Salat & Wudhu =====
  {
    id: "setelah-wudhu",
    judul: "Doa Setelah Wudhu",
    waktu: "Salat & Wudhu",
    arab:
      "أَشْهَدُ أَنْ لَا إِلَٰهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ وَأَشْهَدُ أَنَّ مُحَمَّدًا عَبْدُهُ وَرَسُولُهُ",
    latin:
      "Asyhadu an laa ilaaha illallaah wahdahu laa syariika lah, wa asyhadu anna Muhammadan 'abduhu wa rasuuluh",
    arti:
      "Aku bersaksi bahwa tiada tuhan selain Allah semata, tiada sekutu bagi-Nya, dan aku bersaksi bahwa Muhammad adalah hamba dan utusan-Nya.",
    sumber: "HR. Bukhari no. 845; Muslim no. 234",
  },
  {
    id: "sesudah-adzan",
    judul: "Doa Sesudah Azan",
    waktu: "Salat & Wudhu",
    arab:
      "اللَّهُمَّ رَبَّ هَذِهِ الدَّعْوَةِ التَّامَّةِ وَالصَّلَاةِ الْقَائِمَةِ آتِ مُحَمَّدًا الْوَسِيلَةَ وَالْفَضِيلَةَ وَابْعَثْهُ مَقَامًا مَحْمُودًا الَّذِي وَعَدْتَهُ",
    latin:
      "Allahumma rabba haadzihid-da'watit-taammah wash-shalaatil-qaa'imah, aati Muhammadan wasiilata wal-fadhiilah, wab'athhu maqaaman mahmuudan alladzii wa'adtah",
    arti:
      "Ya Allah, Tuhan pemilik seruan yang sempurna dan salat yang ditegakkan, berilah Nabi Muhammad wasilah dan keutamaan, serta bangkitkan beliau ke kedudukan yang terpuji yang telah Engkau janjikan.",
    sumber: "HR. Bukhari no. 614",
  },
  {
    id: "setelah-salat",
    judul: "Doa Setelah Salat Fardhu",
    waktu: "Salat & Wudhu",
    arab: "اللَّهُمَّ أَعِنِّي عَلَى ذِكْرِكَ وَشُكْرِكَ وَحُسْنِ عِبَادَتِكَ",
    latin: "Allahumma a'innii 'alaa dzikrika wa syukrika wa husni 'ibaadatik",
    arti:
      "Ya Allah, tolonglah aku untuk selalu mengingat-Mu, bersyukur kepada-Mu, dan beribadah dengan baik kepada-Mu.",
    sumber: "HR. Abu Dawud no. 1522; An-Nasa'i (sahih)",
  },

  // ===== Makan =====
  {
    id: "sebelum-makan",
    judul: "Doa Sebelum Makan",
    waktu: "Makan",
    arab: "بِسْمِ اللَّهِ وَعَلَى بَرَكَةِ اللَّهِ",
    latin: "Bismillahi wa 'ala barakatillah",
    arti: "Dengan nama Allah dan atas berkah Allah.",
  },
  {
    id: "setelah-makan",
    judul: "Doa Setelah Makan",
    waktu: "Makan",
    arab:
      "الْحَمْدُ لِلَّهِ الَّذِي أَطْعَمَنَا وَسَقَانَا وَجَعَلَنَا مُسْلِمِينَ",
    latin:
      "Alhamdulillahilladzi ath'amanaa wa saqaaanaa wa ja'alanaa muslimiin",
    arti:
      "Segala puji bagi Allah yang memberi kami makan dan minum serta menjadikan kami muslim.",
    sumber: "HR. Abu Dawud no. 3850; Tirmidzi no. 3457",
  },
  {
    id: "berbuka-puasa",
    judul: "Doa Berbuka Puasa",
    waktu: "Makan",
    arab:
      "ذَهَبَ الظَّمَأُ وَابْتَلَّتِ الْعُرُوقُ وَثَبَتَ الْأَجْرُ إِنْ شَاءَ اللَّهُ",
    latin:
      "Dzahabazh-zhama'u wabtallatil-'uruuqu wa thabatal-ajru insyaa Allah",
    arti:
      "Telah hilang dahaga, urat-urat telah basah, dan pahala telah tetap, insya Allah.",
    sumber: "HR. Abu Dawud no. 2357",
  },

  // ===== Rumah & Masjid =====
  {
    id: "keluar-rumah",
    judul: "Doa Keluar Rumah",
    waktu: "Rumah & Masjid",
    arab:
      "بِسْمِ اللَّهِ تَوَكَّلْتُ عَلَى اللَّهِ وَلَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ",
    latin:
      "Bismillahi tawakkaltu 'alallah, wa laa haula wa laa quwwata illaa billah",
    arti:
      "Dengan nama Allah aku bertawakal kepada Allah; tiada daya dan kekuatan kecuali dengan pertolongan Allah.",
    sumber: "HR. Abu Dawud no. 5095; Tirmidzi no. 3426",
  },
  {
    id: "masuk-rumah",
    judul: "Doa Masuk Rumah",
    waktu: "Rumah & Masjid",
    arab:
      "بِسْمِ اللَّهِ وَلَجْنَا وَبِسْمِ اللَّهِ خَرَجْنَا وَعَلَى رَبِّنَا تَوَكَّلْنَا",
    latin:
      "Bismillaahi walajnaa wa bismillaahi kharajnaa wa 'alaa rabbinaa tawakkalnaa",
    arti:
      "Dengan nama Allah kami masuk, dan dengan nama Allah kami keluar, dan kepada Tuhan kami bertawakal.",
    sumber: "HR. Abu Dawud no. 5096 (sahih)",
  },
  {
    id: "masuk-masjid",
    judul: "Doa Masuk Masjid",
    waktu: "Rumah & Masjid",
    arab: "اللَّهُمَّ افْتَحْ لِي أَبْوَابَ رَحْمَتِكَ",
    latin: "Allahummiftah lii abwaaba rahmatik",
    arti: "Ya Allah, bukakanlah untukku pintu-pintu rahmat-Mu.",
    sumber: "HR. Bukhari no. 6307; Muslim no. 713",
  },
  {
    id: "keluar-masjid",
    judul: "Doa Keluar Masjid",
    waktu: "Rumah & Masjid",
    arab: "اللَّهُمَّ إِنِّي أَسْأَلُكَ مِنْ فَضْلِكَ",
    latin: "Allahumma innii as'aluka min fadhlik",
    arti: "Ya Allah, sesungguhnya aku memohon kepada-Mu sebagian karunia-Mu.",
    sumber: "HR. Bukhari no. 6307; Muslim no. 713",
  },

  // ===== Perjalanan =====
  {
    id: "perjalanan",
    judul: "Doa Memulai Perjalanan",
    waktu: "Perjalanan",
    arab:
      "سُبْحَانَ الَّذِي سَخَّرَ لَنَا هَذَا وَمَا كُنَّا لَهُ مُقْرِنِينَ وَإِنَّا إِلَى رَبِّنَا لَمُنْقَلِبُونَ",
    latin:
      "Subhaanal-ladzii sakhkhara lanaa haadzaa wa maa kunnaa lahuu muqriniin, wa innaa ilaa rabbinaa lamunqalibuun",
    arti:
      "Maha suci Allah yang menundukkan (kendaraan) ini bagi kami, padahal kami tidak mampu menguasainya, dan sesungguhnya hanya kepada Tuhan kami kami akan kembali.",
    sumber: "HR. Bukhari no. 2973; Muslim no. 1342",
  },
  {
    id: "pulang-perjalanan",
    judul: "Doa Pulang dari Perjalanan",
    waktu: "Perjalanan",
    arab:
      "اللَّهُ أَكْبَرُ اللَّهُ أَكْبَرُ اللَّهُ أَكْبَرُ أَئُوبُونَ تَائِبُونَ عَابِدُونَ لِرَبِّنَا حَامِدُونَ",
    latin:
      "Allahu akbar, Allahu akbar, Allahu akbar, a'ibuuna taa'ibuuna 'aabiduuna lirabbinaa haamiduun",
    arti:
      "Allah Maha Besar (tiga kali); kami kembali, bertobat, menyembah, dan memuji Tuhan kami.",
    sumber: "HR. Muslim no. 1342",
  },

  // ===== Harian =====
  {
    id: "keberkahan",
    judul: "Doa Memohon Keberkahan",
    waktu: "Harian",
    arab:
      "اللَّهُمَّ بَارِكْ لَنَا فِي أَمْوَالِنَا وَأَوْلَادِنَا وَأَرْزَاقِنَا",
    latin: "Allahumma baarik lanaa fii amwaalinaa wa awlaadinaa wa arzaaqinaa",
    arti:
      "Ya Allah, berkahilah untuk kami harta kami, anak cucu kami, dan rezeki kami.",
  },
  {
    id: "pertolongan",
    judul: "Doa Memohon Pertolongan (Doa Yunus)",
    waktu: "Harian",
    arab: "لَا إِلَهَ إِلَّا أَنْتَ سُبْحَانَكَ إِنِّي كُنْتُ مِنَ الظَّالِمِينَ",
    latin: "Laa ilaaha illaa anta subhaanaka innii kuntu minazh-zhaalimiin",
    arti:
      "Tiada tuhan selain Engkau, Maha suci Engkau; sesungguhnya aku termasuk orang yang menzalimi diri sendiri.",
    sumber: "QS. Al-Anbiya: 87 — HR. Tirmidzi no. 3505",
  },
  {
    id: "istighfar",
    judul: "Doa Istigfar Harian",
    waktu: "Harian",
    arab: "أَسْتَغْفِرُ اللَّهَ الْعَظِيمَ وَأَتُوبُ إِلَيْهِ",
    latin: "Astaghfirullahal-'azhiim wa atuubu ilaih",
    arti:
      "Aku memohon ampun kepada Allah Yang Maha Agung dan bertaubat kepada-Nya.",
    sumber: "HR. Bukhari no. 6307",
  },
  {
    id: "kaffaratul-majelis",
    judul: "Doa Memisahkan Majelis (Kaffaratul Majelis)",
    waktu: "Harian",
    arab:
      "سُبْحَانَكَ اللَّهُمَّ وَبِحَمْدِكَ أَشْهَدُ أَنْ لَا إِلَٰهَ إِلَّا أَنْتَ أَسْتَغْفِرُكَ وَأَتُوبُ إِلَيْكَ",
    latin:
      "Subhaanaka Allahumma wa bihamdika, asyhadu an laa ilaaha illaa anta, astaghfiruka wa atuubu ilaik",
    arti:
      "Maha suci Engkau ya Allah dan segala puji bagi-Mu; aku bersaksi bahwa tiada tuhan selain Engkau; aku memohon ampun kepada-Mu dan bertaubat kepada-Mu.",
    sumber: "HR. Tirmidzi no. 3433 (sahih)",
  },
  {
    id: "pakaian-baru",
    judul: "Doa Memakai Pakaian Baru",
    waktu: "Harian",
    arab:
      "اللَّهُمَّ لَكَ الْحَمْدُ أَنْتَ كَسَوْتَنِيهِ أَسْأَلُكَ مِنْ خَيْرِهِ وَخَيْرِ مَا صُنِعَ لَهُ وَأَعُوذُ بِكَ مِنْ شَرِّهِ وَشَرِّ مَا صُنِعَ لَهُ",
    latin:
      "Allahumma lakal-hamdu anta kasautaniih, as'aluka min khairihi wa khairi maa shuni'a lah, wa a'uudzu bika min syarrihi wa syarri maa shuni'a lah",
    arti:
      "Ya Allah, bagi-Mu segala puji; Engkau telah memakaikannya kepadaku. Aku mohon kebaikannya dan kebaikan yang diciptakan untuknya, dan aku berlindung kepada-Mu dari keburukannya dan keburukan yang diciptakan untuknya.",
    sumber: "HR. Abu Dawud no. 4020 (sahih)",
  },
  {
    id: "masuk-toilet",
    judul: "Doa Masuk Toilet",
    waktu: "Harian",
    arab: "اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنَ الْخُبُثِ وَالْخَبَائِثِ",
    latin: "Allahumma innii a'uudzu bika minal-khubutsi wal-khabaaitsi",
    arti:
      "Ya Allah, aku berlindung kepada-Mu dari (bisikan) setan laki-laki dan setan perempuan.",
    sumber: "HR. Bukhari no. 142; Muslim no. 375",
  },
  {
    id: "keluar-toilet",
    judul: "Doa Keluar Toilet",
    waktu: "Harian",
    arab: "غُفْرَانَكَ",
    latin: "Ghufraanak",
    arti: "Aku memohon ampun kepada-Mu.",
    sumber: "HR. Abu Dawud no. 30; Tirmidzi no. 7",
  },
  {
    id: "ilmu-bermanfaat",
    judul: "Doa Ilmu Bermanfaat & Rezeki Baik",
    waktu: "Harian",
    arab:
      "اللَّهُمَّ إِنِّي أَسْأَلُكَ عِلْمًا نَافِعًا وَرِزْقًا طَيِّبًا وَعَمَلًا مُتَقَبَّلًا",
    latin:
      "Allahumma innii as'aluka 'ilmaan naafi'an wa rizqan thayyiban wa 'amalan mutaqabbalan",
    arti:
      "Ya Allah, aku memohon kepada-Mu ilmu yang bermanfaat, rezeki yang baik, dan amal yang diterima.",
    sumber: "HR. Ibnu Majah no. 925 (sahih)",
  },
  {
    id: "istikharah",
    judul: "Doa Istikharah (Memohon Pilihan)",
    waktu: "Harian",
    arab:
      "اللَّهُمَّ إِنِّي أَسْتَخِيرُكَ بِعِلْمِكَ وَأَسْتَقْدِرُكَ بِقُدْرَتِكَ وَأَسْأَلُكَ مِنْ فَضْلِكَ الْعَظِيمِ فَإِنَّكَ تَقْدِرُ وَلَا أَقْدِرُ وَتَعْلَمُ وَلَا أَعْلَمُ وَأَنْتَ عَلَّامُ الْغُيُوبِ، اللَّهُمَّ إِنْ كُنْتَ تَعْلَمُ أَنَّ هَذَا الْأَمْرَ خَيْرٌ لِي فِي دِينِي وَمَعَاشِي وَعَاقِبَةِ أَمْرِي فَاقْدُرْهُ لِي وَيَسِّرْهُ لِي ثُمَّ بَارِكْ لِي فِيهِ، وَإِنْ كُنْتَ تَعْلَمُ أَنَّ هَذَا الْأَمْرَ شَرٌّ لِي فِي دِينِي وَمَعَاشِي وَعَاقِبَةِ أَمْرِي فَاصْرِفْهُ عَنِّي وَاصْرِفْنِي عَنْهُ وَاقْدُرْ لِي الْخَيْرَ حَيْثُ كَانَ ثُمَّ أَرْضِنِي بِهِ",
    latin:
      "Allahumma innii astakhiiruka bi'ilmika wa astaqdiruka biqudratika wa as'aluka min fadhlikal-'azhiim, fa-innaka taqdiru wa laa aqdiru, wa ta'lamu wa laa a'lamu, wa anta 'allaamul-ghuyuub. Allahumma in kunta ta'lamu anna haadzal-amra khairun lii fii diinii wa ma'aasyii wa 'aaqibati amrii, faqdurhu lii wa yassirhu lii tsumma baarik lii fiih. Wa in kunta ta'lamu annahu syarrun lii fii diinii wa ma'aasyii wa 'aaqibati amrii, fashrifhu 'annii wash-rifnii 'anhu, waqdur liil-khaira haitsu kaan tsumma ardhinii bih",
    arti:
      "Ya Allah, aku memohon pilihan kepada-Mu dengan ilmu-Mu, memohon kekuatan dengan kekuasaan-Mu, dan memohon dari karunia-Mu yang agung — sesungguhnya Engkau Maha Kuasa dan aku tidak, Engkau Maha Mengetahui dan aku tidak, Engkau Maha Mengetahui segala yang gaib. Ya Allah, jika Engkau mengetahui urusan ini baik bagiku dalam agamaku, penghidupanku, dan akhir urusanku, maka tetapkanlah untukku, mudahkanlah, dan berkahilah untukku. Jika Engkau mengetahui urusan ini buruk bagiku dalam agamaku, penghidupanku, dan akhir urusanku, maka palingkanlah ia dariku dan palingkanlah aku darinya, tetapkanlah kebaikan di mana pun ia berada, lalu ridhailah aku dengannya.",
    sumber: "HR. Bukhari no. 1162",
  },
  {
    id: "saat-marah",
    judul: "Doa Saat Marah",
    waktu: "Harian",
    arab: "أَعُوذُ بِاللَّهِ مِنَ الشَّيْطَانِ الرَّجِيمِ",
    latin: "A'uudzu billaahi minasy-syaithaanir-rajiim",
    arti: "Aku berlindung kepada Allah dari setan yang terkutuk.",
    sumber: "HR. Bukhari no. 3282; Muslim no. 2610",
  },
  {
    id: "saat-hujan",
    judul: "Doa Saat Turun Hujan",
    waktu: "Harian",
    arab: "اللَّهُمَّ صَيِّبًا نَافِعًا",
    latin: "Allahumma shayyiban naafi'aan",
    arti: "Ya Allah, turunkanlah hujan yang bermanfaat.",
    sumber: "HR. Bukhari no. 1032",
  },
  {
    id: "bulan-baru",
    judul: "Doa Melihat Hilal (Bulan Baru)",
    waktu: "Harian",
    arab:
      "اللَّهُمَّ أَهِلَّهُ عَلَيْنَا بِالْأَمْنِ وَالْإِيمَانِ وَالسَّلَامَةِ وَالْإِسْلَامِ رَبِّي وَرَبُّكَ اللَّهُ",
    latin:
      "Allahumma ahillahu 'alainaa bil-amni wal-iimaani was-salaamati wal-islaam, rabbi wa rabbukallah",
    arti:
      "Ya Allah, semoga bulan baru ini hadir bagi kami membawa aman, iman, keselamatan, dan Islam. Tuhanku dan Tuhanmu adalah Allah.",
    sumber: "HR. Tirmidzi no. 3451; Ibnu Majah no. 1248 (sahih)",
  },
  {
    id: "musibah",
    judul: "Doa Menghadapi Musibah",
    waktu: "Harian",
    arab:
      "إِنَّا لِلَّهِ وَإِنَّا إِلَيْهِ رَاجِعُونَ اللَّهُمَّ أْجُرْنِي فِي مُصِيبَتِي وَأَخْلِفْ لِي خَيْرًا مِنْهَا",
    latin:
      "Innaa lillaahi wa innaa ilaihi raaji'uun, Allahumma ajurnii fii mushiibatii wa akhlif lii khairan minhaa",
    arti:
      "Sesungguhnya kami milik Allah dan kepada-Nya kami kembali. Ya Allah, berilah aku pahala atas musibahku dan gantilah untukku dengan yang lebih baik darinya.",
    sumber: "HR. Bukhari no. 5641 (Ummu Salamah)",
  },

  // ===== Al-Qur'an =====
  {
    id: "q-dunia-akhirat",
    judul: "Doa Kebaikan Dunia & Akhirat",
    waktu: "Al-Qur'an",
    arab:
      "رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً وَفِي الْآخِرَةِ حَسَنَةً وَقِنَا عَذَابَ النَّارِ",
    latin:
      "Rabbanaa aatinaa fid-dunyaa hasanah wa fil-aakhirati hasanah wa qinaa 'adzaaban-naar",
    arti:
      "Ya Tuhan kami, berilah kami kebaikan di dunia dan kebaikan di akhirat, dan lindungilah kami dari azab neraka.",
    sumber: "QS. Al-Baqarah: 201",
  },
  {
    id: "q-hati-tetap",
    judul: "Doa Hati Tidak Menyimpang",
    waktu: "Al-Qur'an",
    arab:
      "رَبَّنَا لَا تُزِغْ قُلُوبَنَا بَعْدَ إِذْ هَدَيْتَنَا وَهَبْ لَنَا مِنْ لَدُنْكَ رَحْمَةً إِنَّكَ أَنْتَ الْوَهَّابُ",
    latin:
      "Rabbanaa laa tuzigh quluubanaa ba'da idz hadaitanaa, wa hab lanaa mil-ladunka rahmah, innaka antal-wahhaab",
    arti:
      "Ya Tuhan kami, janganlah Engkau biarkan hati kami menyimpang setelah Engkau memberi petunjuk kepada kami, dan anugerahkanlah kepada kami rahmat dari sisi-Mu — sesungguhnya Engkau Maha Pemberi.",
    sumber: "QS. Ali 'Imran: 8",
  },
  {
    id: "q-baqarah-286",
    judul: "Doa Ampunan & Pertolongan",
    waktu: "Al-Qur'an",
    arab:
      "رَبَّنَا لَا تُؤَاخِذْنَا إِنْ نَسِينَا أَوْ أَخْطَأْنَا رَبَّنَا وَلَا تَحْمِلْ عَلَيْنَا إِصْرًا كَمَا حَمَلْتَهُ عَلَى الَّذِينَ مِنْ قَبْلِنَا رَبَّنَا وَلَا تُحَمِّلْنَا مَا لَا طَاقَةَ لَنَا بِهِ وَاعْفُ عَنَّا وَاغْفِرْ لَنَا وَارْحَمْنَا أَنْتَ مَوْلَانَا فَانْصُرْنَا عَلَى الْقَوْمِ الْكَافِرِينَ",
    latin:
      "Rabbanaa laa tu'aakhidznaa in nasiinaa aw akhthanaa, rabbanaa wa laa tahmil 'alainaa ishran kamaa hamaltahu 'alalladziina min qablinaa, rabbanaa wa laa tuhammilnaa maa laa thaaqata lanaa bih, wa'fu 'annaa waghfir lanaa warhamnaa, anta maulaanaa fanshurnaa 'alalqaumil-kaafiriin",
    arti:
      "Ya Tuhan kami, janganlah Engkau siksa kami jika kami lupa atau keliru; janganlah Engkau bebankan kepada kami beban sebagaimana Engkau bebankan kepada orang-orang sebelum kami; janganlah Engkau pikulkan pada kami apa yang tidak kami kuasai. Maafkan kami, ampunilah kami, rahmatilah kami — Engkau pelindung kami, maka tolonglah kami melawan kaum kafir.",
    sumber: "QS. Al-Baqarah: 286",
  },
  {
    id: "q-lapang-dada",
    judul: "Doa Kelapangan Dada (Doa Musa)",
    waktu: "Al-Qur'an",
    arab:
      "رَبِّ اشْرَحْ لِي صَدْرِي وَيَسِّرْ لِي أَمْرِي وَاحْلُلْ عُقْدَةً مِنْ لِسَانِي يَفْقَهُوا قَوْلِي",
    latin:
      "Rabbisyroh lii shadrii wa yassir lii amrii, wahlul 'uqdatan min lisaanii yafqahuu qaolii",
    arti:
      "Ya Tuhanku, lapangkanlah dadaku, mudahkanlah urusanku, dan lepaslah simpungan dari lidahku agar mereka mengerti ucapanku.",
    sumber: "QS. Thaha: 25–28",
  },
  {
    id: "q-qurrata-ayun",
    judul: "Doa Penyejuk Hati (Keluarga & Keturunan)",
    waktu: "Al-Qur'an",
    arab:
      "رَبَّنَا هَبْ لَنَا مِنْ أَزْوَاجِنَا وَذُرِّيَّاتِنَا قُرَّةَ أَعْيُنٍ وَاجْعَلْنَا لِلْمُتَّقِينَ إِمَامًا",
    latin:
      "Rabbanaa hab lanaa min azwaajinaa wa dzurriyyaatinaa qurrata a'yunin waj'alnaa lilmuttaqiina imaamaa",
    arti:
      "Ya Tuhan kami, anugerahkanlah kepada kami pasangan dan keturunan kami sebagai penyejuk hati, dan jadikanlah kami pemimpin bagi orang-orang bertakwa.",
    sumber: "QS. Al-Furqan: 74",
  },
  {
    id: "q-ibrahim-40",
    judul: "Doa Kegigihan Salat (Doa Ibrahim)",
    waktu: "Al-Qur'an",
    arab:
      "رَبِّ اجْعَلْنِي مُقِيمَ الصَّلَاةِ وَمِنْ ذُرِّيَّتِي رَبَّنَا وَتَقَبَّلْ دُعَاءِ",
    latin:
      "Rabbij'alnii muqimash-shalaati wa min dzurriyyatii, rabbanaa wa taqabbal du'aa'",
    arti:
      "Ya Tuhanku, jadikanlah aku dan keturunanku orang-orang yang tetap menegakkan salat. Ya Tuhan kami, perkenankanlah doa kami.",
    sumber: "QS. Ibrahim: 40",
  },
  {
    id: "q-zidni-ilma",
    judul: "Doa Bertambah Ilmu",
    waktu: "Al-Qur'an",
    arab: "رَبِّ زِدْنِي عِلْمًا",
    latin: "Rabbi zidnii 'ilmaa",
    arti: "Ya Tuhanku, tambahkanlah ilmu kepadaku.",
    sumber: "QS. Thaha: 114",
  },
];

export interface ZikirItem {
  id: string;
  arab: string;
  latin: string;
  arti: string;
  target: number;
}

/** Zikir tasbih setelah salat (hitungan standar) */
export const ZIKIR_SETELAH_SALAT: ZikirItem[] = [
  {
    id: "tasbih",
    arab: "سُبْحَانَ اللَّهِ",
    latin: "Subhanallah",
    arti: "Maha suci Allah",
    target: 33,
  },
  {
    id: "tahmid",
    arab: "الْحَمْدُ لِلَّهِ",
    latin: "Alhamdulillah",
    arti: "Segala puji bagi Allah",
    target: 33,
  },
  {
    id: "takbir",
    arab: "اللَّهُ أَكْبَرُ",
    latin: "Allahu Akbar",
    arti: "Allah Maha Besar",
    target: 33,
  },
  {
    id: "tahlil",
    arab:
      "لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ",
    latin:
      "Laa ilaaha illallahu wahdahu laa syariika lah, lahul mulku wa lahul hamdu wa huwa 'alaa kulli syai'in qadiir",
    arti:
      "Tiada tuhan selain Allah semata, tiada sekutu bagi-Nya; bagi-Nya kerajaan dan puji; dan Dia Maha Kuasa atas segala sesuatu.",
    target: 1,
  },
];
