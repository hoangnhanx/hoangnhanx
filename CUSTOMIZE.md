# Cách cập nhật profile

**Trên máy:** bấm đúp `Sua profile.bat`, sửa trong trang vừa mở, rồi bấm **Update**. Cần có Node.js và Git.

**Ở máy khác hoặc điện thoại:** mở [content.yml](content.yml) trên GitHub, bấm cây bút, sửa rồi bấm **Commit changes**.

Cả hai cách đều sửa cùng một file `content.yml`. Sau 1-2 phút GitHub tự vẽ lại. Nếu không thấy đổi, xem tab **Actions**: chỗ sai được ghi bằng tiếng Việt ở bước `npm run render`.

Chỗ nào để trống thì tự ẩn: nút chưa có link, mục chưa có card, con số bằng 0. Thêm chứng chỉ đầu tiên thì khung trống đổi thành bằng thật, và ô đếm chứng chỉ tự hiện trong phần Stats.

`README.md` và `profile/cards/` được tạo tự động, đừng sửa tay. Nét vẽ và màu sắc nằm trong `profile/comic.mjs`.
