const SHOW_PRESETS=[
  {
    "schemaVersion": 1,
    "status": "demo",
    "title": "Đấu trường tri thức – giả lập",
    "teams": [
      {
        "id": "T1",
        "name": "Đội 1"
      },
      {
        "id": "T2",
        "name": "Đội 2"
      },
      {
        "id": "T3",
        "name": "Đội 3"
      },
      {
        "id": "T4",
        "name": "Đội 4"
      }
    ],
    "rounds": [
      {
        "id": "R1",
        "name": "Khởi động",
        "mode": "all",
        "questions": [
          {
            "id": "Q01",
            "category": "Số liệu",
            "prompt": "12 + 8 bằng bao nhiêu?",
            "answer": "20",
            "points": 10,
            "seconds": 30,
            "penalty": 0
          },
          {
            "id": "Q02",
            "category": "Văn thư",
            "prompt": "Thông tin nào giúp truy xuất tài liệu nguồn?",
            "answer": "Tên, số hiệu hoặc đường dẫn.",
            "points": 10,
            "seconds": 30,
            "penalty": 0
          },
          {
            "id": "Q03",
            "category": "CNTT",
            "prompt": "Bản sao dữ liệu phục vụ phục hồi được gọi là gì?",
            "answer": "Bản sao lưu.",
            "points": 10,
            "seconds": 30,
            "penalty": 0
          }
        ]
      },
      {
        "id": "R2",
        "name": "Giành quyền trả lời",
        "mode": "buzzer",
        "questions": [
          {
            "id": "Q04",
            "category": "Số liệu",
            "prompt": "75% của 40 bằng bao nhiêu?",
            "answer": "30",
            "points": 20,
            "seconds": 15,
            "penalty": 5
          },
          {
            "id": "Q05",
            "category": "Hành chính",
            "prompt": "Hai bảng số liệu mâu thuẫn: cần làm gì trước khi kết luận?",
            "answer": "Đối chiếu và xác minh.",
            "points": 20,
            "seconds": 15,
            "penalty": 5
          },
          {
            "id": "Q06",
            "category": "Lịch",
            "prompt": "Tháng 11 có bao nhiêu ngày?",
            "answer": "30",
            "points": 20,
            "seconds": 15,
            "penalty": 5
          }
        ]
      },
      {
        "id": "R3",
        "name": "Đấu trường chủ đề",
        "mode": "board",
        "questions": [
          {
            "id": "Q07",
            "category": "CNTT",
            "prompt": "Định dạng thông dụng của bảng tính Excel?",
            "answer": "XLSX",
            "points": 10,
            "seconds": 20,
            "penalty": 0
          },
          {
            "id": "Q08",
            "category": "CNTT",
            "prompt": "Định dạng văn bản dùng trao đổi dữ liệu có cấu trúc?",
            "answer": "JSON",
            "points": 20,
            "seconds": 30,
            "penalty": 0
          },
          {
            "id": "Q09",
            "category": "Số liệu",
            "prompt": "18/20 bằng bao nhiêu phần trăm?",
            "answer": "90%",
            "points": 10,
            "seconds": 20,
            "penalty": 0
          },
          {
            "id": "Q10",
            "category": "Số liệu",
            "prompt": "50 bản ghi, đã đối chiếu 35; còn bao nhiêu?",
            "answer": "15",
            "points": 20,
            "seconds": 30,
            "penalty": 0
          },
          {
            "id": "Q11",
            "category": "Hành chính",
            "prompt": "Thiếu nguồn xác định thông tin: ghi trạng thái gì?",
            "answer": "Cần xác minh.",
            "points": 10,
            "seconds": 20,
            "penalty": 0
          },
          {
            "id": "Q12",
            "category": "Hành chính",
            "prompt": "Vì sao cần lưu phiên bản văn bản đã sửa?",
            "answer": "Để đối chiếu và truy xuất lịch sử.",
            "points": 20,
            "seconds": 30,
            "penalty": 0
          }
        ]
      }
    ]
  },
  {
    "schemaVersion": 1,
    "status": "demo",
    "title": "Rung chuông vàng – loại trực tiếp giả lập",
    "teams": [
      {
        "id": "T1",
        "name": "Đội 1"
      },
      {
        "id": "T2",
        "name": "Đội 2"
      },
      {
        "id": "T3",
        "name": "Đội 3"
      },
      {
        "id": "T4",
        "name": "Đội 4"
      }
    ],
    "rounds": [
      {
        "id": "E1",
        "name": "Loại trực tiếp",
        "mode": "elimination",
        "questions": [
          {
            "id": "E01",
            "category": "Lịch",
            "prompt": "Một năm có bao nhiêu tháng?",
            "answer": "12",
            "points": 10,
            "seconds": 30,
            "penalty": 0
          },
          {
            "id": "E02",
            "category": "Số liệu",
            "prompt": "2 + 3 × 4 bằng bao nhiêu?",
            "answer": "14",
            "points": 10,
            "seconds": 30,
            "penalty": 0
          },
          {
            "id": "E03",
            "category": "CNTT",
            "prompt": "DOCX thường là loại tài liệu nào?",
            "answer": "Văn bản",
            "points": 10,
            "seconds": 30,
            "penalty": 0
          },
          {
            "id": "E04",
            "category": "Dữ liệu",
            "prompt": "Có nên tự sửa nguồn số liệu chưa xác minh?",
            "answer": "Không.",
            "points": 10,
            "seconds": 30,
            "penalty": 0
          }
        ]
      }
    ]
  }
];
if(typeof module!=="undefined"&&module.exports)module.exports=SHOW_PRESETS;
if(typeof window!=="undefined")window.SHOW_PRESETS=SHOW_PRESETS;
