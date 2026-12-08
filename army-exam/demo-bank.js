const DEMO_BANK=[
  {
    "status": "demo",
    "maxPoints": 10,
    "source": "Ví dụ tự biên soạn, không phải đề thi chính thức.",
    "id": "D01",
    "type": "single",
    "prompt": "Khi sử dụng một tài liệu làm căn cứ biên soạn câu hỏi, thông tin nào giúp kiểm tra nguồn?",
    "options": [
      {
        "id": "a",
        "label": "Tên, số hiệu hoặc đường dẫn của tài liệu"
      },
      {
        "id": "b",
        "label": "Màu nền của tài liệu"
      },
      {
        "id": "c",
        "label": "Tên tệp tùy ý"
      }
    ],
    "answer": "a",
    "explanation": "Thông tin định danh giúp truy xuất và đối chiếu tài liệu gốc."
  },
  {
    "status": "demo",
    "maxPoints": 10,
    "source": "Ví dụ tự biên soạn, không phải đề thi chính thức.",
    "id": "D02",
    "type": "multi",
    "prompt": "Chọn các biện pháp giúp hạn chế sai sót khi tổng hợp dữ liệu giả lập.",
    "options": [
      {
        "id": "a",
        "label": "Đối chiếu số liệu với bảng gốc"
      },
      {
        "id": "b",
        "label": "Kiểm tra tổng cộng"
      },
      {
        "id": "c",
        "label": "Tự thay số liệu khi chưa rõ nguyên nhân"
      },
      {
        "id": "d",
        "label": "Ghi chú chênh lệch cần xác minh"
      }
    ],
    "answer": [
      "a",
      "b",
      "d"
    ],
    "scoring": "partial",
    "explanation": "Đối chiếu, kiểm tra tổng và ghi chú chênh lệch giúp phát hiện lỗi; không tự thay số liệu."
  },
  {
    "status": "demo",
    "maxPoints": 10,
    "source": "Ví dụ tự biên soạn, không phải đề thi chính thức.",
    "id": "D03",
    "type": "tf",
    "prompt": "Một đề thi đã duyệt nên ghi nhận lịch sử sửa đổi để có thể đối chiếu khi cần.",
    "options": [
      {
        "id": "true",
        "label": "Đúng"
      },
      {
        "id": "false",
        "label": "Sai"
      }
    ],
    "answer": "true",
    "explanation": "Lưu phiên bản giúp đối chiếu đề và kết quả."
  },
  {
    "status": "demo",
    "maxPoints": 10,
    "source": "Ví dụ tự biên soạn, không phải đề thi chính thức.",
    "id": "D04",
    "type": "text",
    "prompt": "Điền cụm từ chỉ một bản sao dữ liệu được lưu để phục hồi khi mất bản gốc.",
    "answer": [
      "sao lưu",
      "bản sao lưu",
      "backup"
    ],
    "explanation": "Sao lưu là tạo bản sao phục vụ khôi phục dữ liệu."
  },
  {
    "status": "demo",
    "maxPoints": 10,
    "source": "Ví dụ tự biên soạn, không phải đề thi chính thức.",
    "id": "D05",
    "type": "match",
    "prompt": "Ghép loại tệp với công dụng thông thường.",
    "items": [
      {
        "id": "i1",
        "label": "DOCX"
      },
      {
        "id": "i2",
        "label": "XLSX"
      },
      {
        "id": "i3",
        "label": "PPTX"
      }
    ],
    "options": [
      {
        "id": "a",
        "label": "Văn bản"
      },
      {
        "id": "b",
        "label": "Bảng tính"
      },
      {
        "id": "c",
        "label": "Trình chiếu"
      }
    ],
    "answer": {
      "i1": "a",
      "i2": "b",
      "i3": "c"
    },
    "explanation": "DOCX là tài liệu văn bản, XLSX là bảng tính, PPTX là bản trình chiếu."
  },
  {
    "status": "demo",
    "maxPoints": 10,
    "source": "Ví dụ tự biên soạn, không phải đề thi chính thức.",
    "id": "D06",
    "type": "order",
    "prompt": "Sắp xếp quy trình giả định kiểm tra bảng thống kê.",
    "options": [
      {
        "id": "c",
        "label": "Ghi nhận kết quả kiểm tra"
      },
      {
        "id": "a",
        "label": "Thu thập bảng gốc"
      },
      {
        "id": "d",
        "label": "Lưu bản kết quả"
      },
      {
        "id": "b",
        "label": "Đối chiếu dữ liệu"
      }
    ],
    "answer": [
      "a",
      "b",
      "c",
      "d"
    ],
    "explanation": "Thu thập, đối chiếu, ghi nhận, lưu kết quả."
  },
  {
    "status": "demo",
    "maxPoints": 10,
    "source": "Ví dụ tự biên soạn, không phải đề thi chính thức.",
    "id": "D07",
    "type": "number",
    "prompt": "Trong bài toán giả lập, có 40 bản ghi, 30 bản ghi đạt yêu cầu. Nhập tỷ lệ phần trăm (không nhập dấu %).",
    "answer": 75,
    "tolerance": 0.01,
    "explanation": "30 chia 40 nhân 100 bằng 75%."
  },
  {
    "status": "demo",
    "maxPoints": 10,
    "source": "Ví dụ tự biên soạn, không phải đề thi chính thức.",
    "id": "D08",
    "type": "group",
    "prompt": "Phân loại tư liệu giả lập theo nhóm thông dụng.",
    "items": [
      {
        "id": "i1",
        "label": "Ảnh minh họa"
      },
      {
        "id": "i2",
        "label": "Bảng thống kê"
      },
      {
        "id": "i3",
        "label": "Video hướng dẫn"
      }
    ],
    "options": [
      {
        "id": "a",
        "label": "Đa phương tiện"
      },
      {
        "id": "b",
        "label": "Dữ liệu bảng"
      }
    ],
    "answer": {
      "i1": "a",
      "i2": "b",
      "i3": "a"
    },
    "explanation": "Ảnh và video thuộc đa phương tiện; bảng thống kê thuộc dữ liệu bảng."
  },
  {
    "status": "demo",
    "maxPoints": 10,
    "source": "Ví dụ tự biên soạn, không phải đề thi chính thức.",
    "id": "D09",
    "type": "sjt",
    "prompt": "Trong quá trình rà soát bảng giả lập, phát hiện hai ô có số liệu chênh lệch mà chưa rõ nguyên nhân. Chọn cách phù hợp nhất và ít phù hợp nhất.",
    "options": [
      {
        "id": "a",
        "label": "Đối chiếu nguồn và ghi chú chênh lệch"
      },
      {
        "id": "b",
        "label": "Tạm đánh dấu cần xác minh"
      },
      {
        "id": "c",
        "label": "Tự sửa để tổng đẹp hơn"
      },
      {
        "id": "d",
        "label": "Hỏi người lập bảng để xác nhận"
      }
    ],
    "answer": {
      "best": "a",
      "worst": "c"
    },
    "explanation": "Đối chiếu nguồn là bước phù hợp; không tự sửa số liệu để làm đẹp kết quả."
  },
  {
    "status": "demo",
    "maxPoints": 10,
    "source": "Ví dụ tự biên soạn, không phải đề thi chính thức.",
    "id": "D10",
    "type": "hotspot",
    "prompt": "Chọn các vùng có lỗi rõ ràng trong sơ đồ biểu mẫu giả lập dưới đây.",
    "options": [
      {
        "id": "a",
        "label": "Ngày: 32/12/2026"
      },
      {
        "id": "b",
        "label": "Tổng: 2 + 3 = 6"
      },
      {
        "id": "c",
        "label": "Mã biểu mẫu: DEMO-01"
      },
      {
        "id": "d",
        "label": "Ghi chú: dữ liệu thử nghiệm"
      }
    ],
    "answer": [
      "a",
      "b"
    ],
    "scoring": "all",
    "explanation": "Ngày 32 không hợp lệ; 2 + 3 phải bằng 5."
  }
];
if(typeof module!=="undefined"&&module.exports)module.exports=DEMO_BANK;
if(typeof window!=="undefined")window.DEMO_BANK=DEMO_BANK;
