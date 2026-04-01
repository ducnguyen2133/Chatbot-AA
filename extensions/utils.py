import random

def RANDOM(list):
    return random.choice(list)

def response_list_product(list):
    return '\n'+'\n'.join('\t\t\t • {}'.format(item.capitalize()) for item in list)

def convert_to_float(point):
    try:
        result = float(point)
    except ValueError:
        return False
    return result


def LOWERCASE(entity:str):
    if not entity:
        return entity
    else:
        return entity.lower()


def UPPERCASE(entity:str):
    if not entity:
        return entity
    else:
        return entity.upper()

def look_up_in_domain(major_name):

    look_up_dict = {"Thiết kế đồ họa": ['tkdh','thiết kế đồ họa', 'thiet ke do hoa', 'do hoa', 'thiet ke', 'Thiet ke do hoa', ], 
                    "Quản trị kinh doanh số": ['quan tri kinh doanh','Quản trị kinh doanh', 'kinh doanh số', 'kinh doanh so', 'qtkds'],
                    "Truyền thông đa phương tiện": ['Truyền thông đa phương tiện','truyền thông', 'truyen thong da phuong tien','ngành truyền thông',' Truyen thong da phuong tien'],
                    "Công nghệ truyền thông": ['công nghệ truyền thông', 'Công nghệ truyền thông', 'cong nghe truyen thong'],
                    "Thương mại điện tử": ['tmdt', 'thương mại điện tử', 'Thương mại điện tử', 'thương mại'],
                    "Marketing số": ['marketing', 'Marketing số', 'Marketing so'],
                    "Quản lý logistics và chuỗi cung ứng": ['Quản lý logistics', 'chuỗi cung ứng', 'Quản lý logistics và chuỗi cung ứng', 'quan ly logistics va chuoi cung ung'],
                    "Quản trị văn phòng": ['quan tri van phong', 'qtvp', 'Quản trị văn phòng', 'Quan tri van phong', 'quản trị văn phòng'],
                    "Khoa học máy tính AI Big Data": ['khoa học máy tính', 'AI', 'Bigdata', 'big data', 'khoa hoc may tinh', 'tri tue nhan tao', 'dữ liệu lớn'],
                    "Mạng máy tính và truyền thông dữ liệu": ['Mạng máy tính và truyền thông dữ liệu', 'mmt', 'mạng máy tính và truyền thông dữ liệu', 'mạng máy tính', 'mang may tinh', 'truyền thông dữ liệu', 'truyen thong du lieu'],
                    "Kỹ thuật phần mềm liên kết quốc tế - KNU": ['Kỹ thuật phần mềm liên kết quốc tế', 'knu', 'liên kết quốc tế', 'phần mềm quốc tế', 'KNU', 'phan mem quoc te'],
                    "Hệ thống thông tin": ['hệ thống thông tin', 'httt', 'he thong thong tin', 'thông tin'],
                    "Kỹ thuật phần mềm": ['Kỹ thuật phần mềm', 'ktpm', 'kỹ thuật phần mềm thường', 'ky thuat phan mem'],
                    "Công nghệ thông tin": ['Công nghệ thông tin', 'cong nghe thong tin', 'cntt' ],
                    "Công nghệ thông tin chất lượng cao": ['cntt clc',' chất lượng cao', 'chat luong cao', 'Công nghệ thông tin chất lượng cao',' cong nghe thong tin chat luong cao'],
                    "Công nghệ thông tin quốc tế": ['cntt quoc te', 'cong nghe thong tin quoc te', 'Công nghệ thông tin quốc tế', 'công nghệ thông tin nước ngoài'],
                    "An toàn thông tin": ['an toàn thông tin', 'An toàn thông tin', 'an toan thong tin', 'ngành bảo vệ thông tin'],
                    "Công nghệ ô tô": ['ô tô', 'công nghệ ô tô', 'Công nghệ ô tô', 'cn oto'],
                    "Kỹ thuật điện, điện tử": ['kỹ thuật điện', 'điện tử', 'ky thuat dien', 'dien tu'],
                    "Điện tử - viễn thông": ['Điện tử - viễn thông', 'điện tử viễn thông', ' viễn thông', 'dien tu vien thong'],
                    "Vi mạch bán dẫn": ['vi mạch bán dẫn', 'Vi mạch', ' vi mach', 'Vi mach'],
                    "Tự động hóa": [' Ngành tự động', 'tự động hóa', 'tu dong hoa', 'tdh'], 
                    "Cơ điện tử": ['cơ điện tử', 'Cơ điện tử', 'cdt', 'Co dien tu']                                        
                    }
    # count = 0
    if (major_name):
        for key in look_up_dict.keys():
            if major_name in look_up_dict[key]:
                return key
        return major_name
    else:
        return major_name

def look_up_subject_group(subject_group):
    look_up_dict = {
        "A00": ['A','A00','A0','a','a00','a0'],
        "C01": ['c1','C01','C1','c01'],
        "C14": ['C14','c14'],
        "D01": ['D','D1','D01','d','d1','d01'],
        # "C01": ['C','C01','c','c01'],
        }
    # count = 0
    if (subject_group):
        for key in look_up_dict.keys():
            if subject_group in look_up_dict[key]:
                return key
        return subject_group
    else:
        return subject_group
    
def save_to_file(file_name:str, content:str):
    with open(file_name, 'a',encoding='utf8') as f:
        f.write(content)
        f.write("\n")
        