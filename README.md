# Bản 0 đồng cho ca ca

- Hosting: GitHub Pages miễn phí với repository công khai.
- Lịch tự động: GitHub Actions miễn phí với repository công khai.
- Dữ liệu: đọc bốn bảng xếp hạng công khai, mỗi bảng 50 sản phẩm, loại trùng còn tối đa 100 mã.
- Không cần API key và không mất phí tháng.
- Nguồn công khai có thể đổi giao diện hoặc chặn truy cập tự động. Khi đó web giữ dữ liệu gần nhất; API trả phí chỉ là lựa chọn nâng cấp khi đã có doanh thu.

# Web lọc sản phẩm độc lập

Bộ web này không phụ thuộc Muse. File web chính là một file HTML độc lập, có thể mở trực tiếp trên máy hoặc đưa lên hosting riêng.

## Cách dùng nhanh

1. Mở file HTML của web.
2. Bấm nhập CSV và chọn file chứa tối đa 100 sản phẩm trong ngày.
3. Web tự chấm điểm, loại mã trùng, mã quà tặng ảo và mã hoa hồng quá thấp.
4. Lọc điểm win từ 80, hoa hồng từ 5.000đ mỗi đơn.
5. Chỉ test 3 đến 5 mã đầu bảng.

## Cột CSV

```csv
name,shop,category,price,commission_rate,sales_7d,growth_percent,rating,video_score,url
Dầu sáp ong lau gỗ,Shop mẫu,Đồ gia dụng,81000,10,46527,45,4.6,10,https://example.com
```

Ý nghĩa:

- `name`: tên sản phẩm.
- `shop`: tên shop.
- `category`: ngành hàng.
- `price`: giá bán thấp nhất, đơn vị đồng.
- `commission_rate`: hoa hồng affiliate theo phần trăm.
- `sales_7d`: lượt bán 7 ngày.
- `growth_percent`: tăng trưởng phần trăm so với kỳ trước.
- `rating`: điểm đánh giá từ 0 đến 5.
- `video_score`: khả năng quay video chứng minh hiệu quả, từ 0 đến 10.
- `url`: link sản phẩm.

## Đưa lên hosting riêng

### Netlify

1. Tạo tài khoản Netlify.
2. Chọn Add new site, Deploy manually.
3. Kéo thả thư mục chứa file HTML.
4. Gắn tên miền riêng trong Domain management.

### Vercel

1. Tạo tài khoản Vercel.
2. Import thư mục hoặc repository chứa file HTML.
3. Deploy.
4. Gắn tên miền riêng trong Settings, Domains.

### Cloudflare Pages

1. Tạo project trong Cloudflare Pages.
2. Upload thư mục chứa file HTML hoặc nối GitHub.
3. Gắn tên miền riêng trong Custom domains.

## Cập nhật 100 sản phẩm mỗi ngày

Nguồn dữ liệu có thể là TikTok Affiliate Center, Kalodata, FastMoss hoặc công cụ dữ liệu ca ca đang dùng. Mỗi ngày xuất danh sách, chuẩn hóa thành CSV rồi nhập vào web.

Không nên tự động cào dữ liệu trái điều khoản của nền tảng. Nếu muốn tự động hóa hoàn toàn, cần dùng API hoặc công cụ dữ liệu có quyền truy cập hợp lệ, rồi chạy script `tools/import_csv.py` để tạo file dữ liệu sạch.

## Sao lưu

- Giữ một bản zip trên máy tính.
- Giữ một bản trên Google Drive hoặc ổ cứng ngoài.
- Đưa mã nguồn lên GitHub riêng tư.
- Gắn tên miền thuộc sở hữu của ca ca.

Khi có đủ bốn lớp này, web vẫn thuộc về ca ca ngay cả khi không vào được Muse nữa.
