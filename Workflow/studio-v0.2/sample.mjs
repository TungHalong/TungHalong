export const sample={
  "version": 2,
  "id": "Library-demo",
  "name": "Ứng dụng quản lý tài liệu mẫu",
  "templates": [
    {
      "id": "A",
      "name": "A — Phiếu đăng ký danh mục",
      "fields": [
        {
          "id": "subject",
          "label": "Nội dung",
          "type": "text",
          "required": true
        },
        {
          "id": "priority",
          "label": "Mức độ",
          "type": "text",
          "required": true
        },
        {
          "id": "items",
          "label": "Danh sách tài liệu",
          "type": "list",
          "required": true,
          "rowKey": "key",
          "columns": [
            {
              "id": "key",
              "label": "Mã dòng",
              "type": "text"
            },
            {
              "id": "name",
              "label": "Tên tài liệu",
              "type": "text"
            }
          ]
        }
      ],
      "blocks": [
        {
          "id": "header",
          "kind": "group",
          "title": "Cụm 01 — Đầu văn bản",
          "children": [
            {
              "id": "headerText",
              "kind": "paragraph",
              "text": "VĂN BẢN MINH HỌA — KHÔNG PHẢI BIỂU MẪU CHÍNH THỨC"
            }
          ]
        },
        {
          "id": "meta",
          "kind": "group",
          "title": "Cụm 02 — Thông tin",
          "children": [
            {
              "id": "subjectBlock",
              "kind": "field",
              "field": "subject"
            }
          ]
        },
        {
          "id": "basis",
          "kind": "group",
          "title": "Cụm 03 — Căn cứ",
          "children": [
            {
              "id": "basisText",
              "kind": "paragraph",
              "text": "Nội dung căn cứ do người dùng khai báo."
            }
          ]
        },
        {
          "id": "body",
          "kind": "group",
          "title": "Cụm 04 — Nội dung",
          "children": [
            {
              "id": "P1",
              "kind": "section",
              "title": "Phần 1",
              "numbering": "roman",
              "children": [
                {
                  "id": "Text1",
                  "kind": "paragraph",
                  "text": "Nội dung mẫu 1"
                }
              ]
            },
            {
              "id": "P2",
              "kind": "section",
              "title": "Phần 2",
              "numbering": "roman",
              "children": [
                {
                  "id": "Text2",
                  "kind": "paragraph",
                  "text": "Nội dung mẫu 2"
                }
              ]
            },
            {
              "id": "P3",
              "kind": "section",
              "title": "Phần 3",
              "numbering": "roman",
              "children": [
                {
                  "id": "P3A",
                  "kind": "section",
                  "title": "Danh mục",
                  "numbering": "decimal",
                  "children": [
                    {
                      "id": "P3Aa",
                      "kind": "section",
                      "title": "Bảng",
                      "numbering": "alpha",
                      "children": [
                        {
                          "id": "listBlock",
                          "kind": "table",
                          "field": "items"
                        }
                      ]
                    }
                  ]
                }
              ]
            },
            {
              "id": "P4",
              "kind": "section",
              "title": "Phần 4",
              "numbering": "roman",
              "children": [
                {
                  "id": "Text4",
                  "kind": "paragraph",
                  "text": "Nội dung mẫu 4"
                }
              ]
            },
            {
              "id": "P5",
              "kind": "section",
              "title": "Phần 5",
              "numbering": "roman",
              "children": [
                {
                  "id": "Text5",
                  "kind": "paragraph",
                  "text": "Nội dung mẫu 5"
                }
              ]
            },
            {
              "id": "P6",
              "kind": "section",
              "title": "Phần 6",
              "numbering": "roman",
              "children": [
                {
                  "id": "Text6",
                  "kind": "paragraph",
                  "text": "Nội dung mẫu 6"
                }
              ]
            },
            {
              "id": "P7",
              "kind": "section",
              "title": "Phần 7",
              "numbering": "roman",
              "children": [
                {
                  "id": "Text7",
                  "kind": "paragraph",
                  "text": "Nội dung mẫu 7"
                }
              ]
            },
            {
              "id": "P8",
              "kind": "section",
              "title": "Phần 8",
              "numbering": "roman",
              "children": [
                {
                  "id": "Text8",
                  "kind": "paragraph",
                  "text": "Nội dung mẫu 8"
                }
              ]
            },
            {
              "id": "P9",
              "kind": "section",
              "title": "Phần 9",
              "numbering": "roman",
              "children": [
                {
                  "id": "Text9",
                  "kind": "paragraph",
                  "text": "Nội dung mẫu 9"
                }
              ]
            }
          ]
        },
        {
          "id": "recipients",
          "kind": "group",
          "title": "Cụm 05 — Nơi nhận",
          "children": []
        },
        {
          "id": "signature",
          "kind": "group",
          "title": "Cụm 06 — Chữ ký",
          "children": []
        },
        {
          "id": "appendix",
          "kind": "group",
          "title": "Cụm 07 — Phụ lục",
          "children": []
        }
      ]
    },
    {
      "id": "B",
      "name": "B — Phiếu xác nhận danh mục",
      "fields": [
        {
          "id": "subject",
          "label": "Nội dung",
          "type": "text",
          "required": true
        },
        {
          "id": "total",
          "label": "Số dòng",
          "type": "number",
          "required": true
        },
        {
          "id": "rows",
          "label": "Danh sách",
          "type": "list",
          "required": true,
          "rowKey": "key",
          "columns": [
            {
              "id": "key",
              "label": "Mã dòng",
              "type": "text"
            },
            {
              "id": "name",
              "label": "Tên tài liệu",
              "type": "text"
            }
          ]
        }
      ],
      "blocks": [
        {
          "id": "Bheader",
          "kind": "group",
          "title": "PHIẾU XÁC NHẬN MẪU",
          "children": [
            {
              "id": "Btext",
              "kind": "paragraph",
              "text": "Xác nhận {{total}} dòng thuộc nội dung {{subject}}."
            },
            {
              "id": "Blist",
              "kind": "table",
              "field": "rows"
            }
          ]
        }
      ]
    },
    {
      "id": "C",
      "name": "C — Phiếu theo dõi",
      "fields": [
        {
          "id": "detail",
          "label": "Nội dung",
          "type": "text",
          "required": true
        },
        {
          "id": "qty",
          "label": "Số dòng",
          "type": "number",
          "required": true
        }
      ],
      "blocks": [
        {
          "id": "Cheader",
          "kind": "group",
          "title": "PHIẾU THEO DÕI MẪU",
          "children": [
            {
              "id": "Ctext",
              "kind": "paragraph",
              "text": "Theo dõi {{detail}}: {{qty}} dòng."
            }
          ]
        }
      ]
    },
    {
      "id": "D",
      "name": "D — Thông báo ưu tiên",
      "fields": [
        {
          "id": "detail",
          "label": "Nội dung",
          "type": "text",
          "required": true
        }
      ],
      "blocks": [
        {
          "id": "Dtext",
          "kind": "paragraph",
          "text": "Ưu tiên: {{detail}}."
        }
      ]
    }
  ],
  "rules": [
    {
      "id": "AB",
      "from": "A",
      "to": "B",
      "defaultProfile": "grouped",
      "profiles": [
        {
          "id": "grouped",
          "label": "Một phiếu + danh sách",
          "mode": "single",
          "mappings": [
            {
              "op": "copy",
              "src": "subject",
              "dst": "subject"
            },
            {
              "op": "count",
              "src": "items",
              "dst": "total"
            },
            {
              "op": "copy",
              "src": "items",
              "dst": "rows"
            }
          ]
        },
        {
          "id": "individual",
          "label": "Một phiếu cho mỗi dòng",
          "mode": "each",
          "list": "items",
          "mappings": [
            {
              "op": "copy",
              "src": "subject",
              "dst": "subject"
            },
            {
              "op": "one",
              "dst": "total"
            },
            {
              "op": "rowList",
              "dst": "rows"
            }
          ]
        }
      ]
    },
    {
      "id": "BC",
      "from": "B",
      "to": "C",
      "defaultProfile": "default",
      "profiles": [
        {
          "id": "default",
          "label": "Chuyển tiếp",
          "mode": "single",
          "mappings": [
            {
              "op": "copy",
              "src": "subject",
              "dst": "detail"
            },
            {
              "op": "copy",
              "src": "total",
              "dst": "qty"
            }
          ]
        }
      ]
    },
    {
      "id": "AD",
      "from": "A",
      "to": "D",
      "when": {
        "field": "priority",
        "op": "eq",
        "value": "urgent"
      },
      "defaultProfile": "default",
      "profiles": [
        {
          "id": "default",
          "label": "Có ưu tiên",
          "mode": "single",
          "mappings": [
            {
              "op": "copy",
              "src": "subject",
              "dst": "detail"
            }
          ]
        }
      ]
    }
  ]
};
export const demo={
  "subject": "Tài liệu minh họa",
  "priority": "normal",
  "items": [
    {
      "key": "T01",
      "name": "Tài liệu mẫu 1"
    },
    {
      "key": "T02",
      "name": "Tài liệu mẫu 2"
    },
    {
      "key": "T03",
      "name": "Tài liệu mẫu 3"
    },
    {
      "key": "T04",
      "name": "Tài liệu mẫu 4"
    },
    {
      "key": "T05",
      "name": "Tài liệu mẫu 5"
    },
    {
      "key": "T06",
      "name": "Tài liệu mẫu 6"
    },
    {
      "key": "T07",
      "name": "Tài liệu mẫu 7"
    },
    {
      "key": "T08",
      "name": "Tài liệu mẫu 8"
    },
    {
      "key": "T09",
      "name": "Tài liệu mẫu 9"
    },
    {
      "key": "T10",
      "name": "Tài liệu mẫu 10"
    },
    {
      "key": "T11",
      "name": "Tài liệu mẫu 11"
    },
    {
      "key": "T12",
      "name": "Tài liệu mẫu 12"
    },
    {
      "key": "T13",
      "name": "Tài liệu mẫu 13"
    },
    {
      "key": "T14",
      "name": "Tài liệu mẫu 14"
    },
    {
      "key": "T15",
      "name": "Tài liệu mẫu 15"
    },
    {
      "key": "T16",
      "name": "Tài liệu mẫu 16"
    },
    {
      "key": "T17",
      "name": "Tài liệu mẫu 17"
    },
    {
      "key": "T18",
      "name": "Tài liệu mẫu 18"
    },
    {
      "key": "T19",
      "name": "Tài liệu mẫu 19"
    },
    {
      "key": "T20",
      "name": "Tài liệu mẫu 20"
    },
    {
      "key": "T21",
      "name": "Tài liệu mẫu 21"
    },
    {
      "key": "T22",
      "name": "Tài liệu mẫu 22"
    },
    {
      "key": "T23",
      "name": "Tài liệu mẫu 23"
    },
    {
      "key": "T24",
      "name": "Tài liệu mẫu 24"
    },
    {
      "key": "T25",
      "name": "Tài liệu mẫu 25"
    },
    {
      "key": "T26",
      "name": "Tài liệu mẫu 26"
    },
    {
      "key": "T27",
      "name": "Tài liệu mẫu 27"
    },
    {
      "key": "T28",
      "name": "Tài liệu mẫu 28"
    }
  ]
};
