#!/usr/bin/env python3
"""
分形终端艺术生成器 (Fractal Terminal Art Generator)

在终端中生成各种美丽的分形图案，使用 ASCII/Unicode 字符和 ANSI 颜色。
支持多种分形类型：曼德博集合、朱利亚集合、谢尔宾斯基三角形等。

作者：AI Project Creator
许可证：MIT
"""

import argparse
import sys
import math
import os
from typing import Tuple, List, Callable


# ANSI 颜色代码
class Colors:
    """ANSI 颜色代码集合"""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    
    # 前景色
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    
    # 亮色
    BRIGHT_BLACK = "\033[90m"
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"
    
    # 背景色
    BG_BLACK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"
    BG_CYAN = "\033[46m"
    BG_WHITE = "\033[47m"


# 分形字符集（从稀疏到密集）
FRACTAL_CHARS = " .:-=+*#%@"
FRACTAL_CHARS_DETAILED = " .'`^\",:;Il!i><~+_-?][}{1)(|\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"


def mandelbrot(c: complex, max_iter: int = 100) -> int:
    """
    计算曼德博集合的迭代次数
    
    参数:
        c: 复数点
        max_iter: 最大迭代次数
    
    返回:
        迭代次数（如果在集合内返回 max_iter）
    """
    z = 0
    for i in range(max_iter):
        z = z * z + c
        if abs(z) > 2:
            return i
    return max_iter


def julia(z: complex, c: complex, max_iter: int = 100) -> int:
    """
    计算朱利亚集合的迭代次数
    
    参数:
        z: 复数点
        c: 朱利亚常数
        max_iter: 最大迭代次数
    
    返回:
        迭代次数（如果在集合内返回 max_iter）
    """
    for i in range(max_iter):
        z = z * z + c
        if abs(z) > 2:
            return i
    return max_iter


def burning_ship(c: complex, max_iter: int = 100) -> int:
    """
    计算燃烧船分形的迭代次数
    
    参数:
        c: 复数点
        max_iter: 最大迭代次数
    
    返回:
        迭代次数（如果在集合内返回 max_iter）
    """
    z = 0
    for i in range(max_iter):
        z = complex(abs(z.real), abs(z.imag)) ** 2 + c
        if abs(z) > 2:
            return i
    return max_iter


def sierpinski(x: int, y: int) -> bool:
    """
    判断点是否在谢尔宾斯基三角形内
    
    参数:
        x: x 坐标
        y: y 坐标
    
    返回:
        如果在三角形内返回 True
    """
    return (x & y) == 0


def get_color(iteration: int, max_iter: int, color_scheme: str = "rainbow") -> str:
    """
    根据迭代次数获取 ANSI 颜色代码
    
    参数:
        iteration: 迭代次数
        max_iter: 最大迭代次数
        color_scheme: 颜色方案 ("rainbow", "fire", "ice", "mono")
    
    返回:
        ANSI 颜色代码字符串
    """
    if iteration == max_iter:
        return Colors.BLACK
    
    # 归一化到 0-1 范围
    t = iteration / max_iter
    
    if color_scheme == "rainbow":
        # 彩虹色方案
        if t < 0.2:
            return Colors.BLUE
        elif t < 0.4:
            return Colors.CYAN
        elif t < 0.6:
            return Colors.GREEN
        elif t < 0.8:
            return Colors.YELLOW
        else:
            return Colors.RED
    
    elif color_scheme == "fire":
        # 火焰色方案
        if t < 0.33:
            return Colors.RED
        elif t < 0.66:
            return Colors.YELLOW
        else:
            return Colors.WHITE
    
    elif color_scheme == "ice":
        # 冰蓝色方案
        if t < 0.33:
            return Colors.BLUE
        elif t < 0.66:
            return Colors.CYAN
        else:
            return Colors.WHITE
    
    elif color_scheme == "mono":
        # 单色方案
        if t < 0.25:
            return Colors.BLACK
        elif t < 0.5:
            return Colors.WHITE
        elif t < 0.75:
            return Colors.BRIGHT_WHITE
        else:
            return Colors.BOLD + Colors.WHITE
    
    else:
        return Colors.WHITE


def get_char(iteration: int, max_iter: int, charset: str = "standard") -> str:
    """
    根据迭代次数获取 ASCII 字符
    
    参数:
        iteration: 迭代次数
        max_iter: 最大迭代次数
        charset: 字符集 ("standard", "detailed", "blocks")
    
    返回:
        ASCII 字符
    """
    if iteration == max_iter:
        if charset == "blocks":
            return "█"
        return " "
    
    # 归一化到字符集范围
    if charset == "detailed":
        chars = FRACTAL_CHARS_DETAILED
    elif charset == "blocks":
        chars = " ░▒▓█"
    else:
        chars = FRACTAL_CHARS
    
    index = int((iteration / max_iter) * (len(chars) - 1))
    return chars[index]


def render_fractal(
    fractal_func: Callable,
    width: int,
    height: int,
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
    max_iter: int = 100,
    color_scheme: str = "rainbow",
    charset: str = "standard",
    use_color: bool = True
) -> List[str]:
    """
    渲染分形图案为字符串行列表
    
    参数:
        fractal_func: 分形计算函数
        width: 输出宽度（字符数）
        height: 输出高度（行数）
        x_min, x_max: x 轴范围
        y_min, y_max: y 轴范围
        max_iter: 最大迭代次数
        color_scheme: 颜色方案
        charset: 字符集
        use_color: 是否使用颜色
    
    返回:
        字符串行列表
    """
    lines = []
    
    for row in range(height):
        line = ""
        for col in range(width):
            # 将屏幕坐标映射到复平面
            x = x_min + (x_max - x_min) * col / width
            y = y_min + (y_max - y_min) * row / height
            
            # 计算迭代次数
            if fractal_func == sierpinski:
                iteration = 1 if sierpinski(col, row) else 0
                max_val = 1
            else:
                c = complex(x, y)
                iteration = fractal_func(c, max_iter)
                max_val = max_iter
            
            # 获取字符和颜色
            char = get_char(iteration, max_val, charset)
            
            if use_color and fractal_func != sierpinski:
                color = get_color(iteration, max_val, color_scheme)
                line += color + char + Colors.RESET
            else:
                line += char
        
        lines.append(line)
    
    return lines


def render_mandelbrot(
    width: int,
    height: int,
    center_x: float = -0.5,
    center_y: float = 0.0,
    zoom: float = 1.0,
    max_iter: int = 100,
    color_scheme: str = "rainbow",
    charset: str = "standard",
    use_color: bool = True
) -> List[str]:
    """
    渲染曼德博集合
    
    参数:
        width, height: 输出尺寸
        center_x, center_y: 中心点坐标
        zoom: 缩放级别
        max_iter: 最大迭代次数
        color_scheme: 颜色方案
        charset: 字符集
        use_color: 是否使用颜色
    
    返回:
        字符串行列表
    """
    # 计算视窗范围
    aspect_ratio = width / height * 2  # 终端字符通常是高大于宽
    x_range = 3.0 / zoom
    y_range = x_range / aspect_ratio
    
    x_min = center_x - x_range / 2
    x_max = center_x + x_range / 2
    y_min = center_y - y_range / 2
    y_max = center_y + y_range / 2
    
    return render_fractal(
        mandelbrot, width, height,
        x_min, x_max, y_min, y_max,
        max_iter, color_scheme, charset, use_color
    )


def render_julia(
    width: int,
    height: int,
    c_real: float = -0.7,
    c_imag: float = 0.27015,
    zoom: float = 1.0,
    max_iter: int = 100,
    color_scheme: str = "rainbow",
    charset: str = "standard",
    use_color: bool = True
) -> List[str]:
    """
    渲染朱利亚集合
    
    参数:
        width, height: 输出尺寸
        c_real, c_imag: 朱利亚常数
        zoom: 缩放级别
        max_iter: 最大迭代次数
        color_scheme: 颜色方案
        charset: 字符集
        use_color: 是否使用颜色
    
    返回:
        字符串行列表
    """
    # 计算视窗范围
    aspect_ratio = width / height * 2
    x_range = 4.0 / zoom
    y_range = x_range / aspect_ratio
    
    x_min = -x_range / 2
    x_max = x_range / 2
    y_min = -y_range / 2
    y_max = y_range / 2
    
    # 创建绑定了朱利亚常数的函数
    def julia_func(z: complex, max_iter: int) -> int:
        return julia(z, complex(c_real, c_imag), max_iter)
    
    return render_fractal(
        julia_func, width, height,
        x_min, x_max, y_min, y_max,
        max_iter, color_scheme, charset, use_color
    )


def render_burning_ship(
    width: int,
    height: int,
    center_x: float = -0.4,
    center_y: float = -0.6,
    zoom: float = 1.0,
    max_iter: int = 100,
    color_scheme: str = "fire",
    charset: str = "standard",
    use_color: bool = True
) -> List[str]:
    """
    渲染燃烧船分形
    
    参数:
        width, height: 输出尺寸
        center_x, center_y: 中心点坐标
        zoom: 缩放级别
        max_iter: 最大迭代次数
        color_scheme: 颜色方案
        charset: 字符集
        use_color: 是否使用颜色
    
    返回:
        字符串行列表
    """
    # 计算视窗范围
    aspect_ratio = width / height * 2
    x_range = 4.0 / zoom
    y_range = x_range / aspect_ratio
    
    x_min = center_x - x_range / 2
    x_max = center_x + x_range / 2
    y_min = center_y - y_range / 2
    y_max = center_y + y_range / 2
    
    return render_fractal(
        burning_ship, width, height,
        x_min, x_max, y_min, y_max,
        max_iter, color_scheme, charset, use_color
    )


def render_sierpinski(
    width: int,
    height: int,
    use_color: bool = True
) -> List[str]:
    """
    渲染谢尔宾斯基三角形
    
    参数:
        width, height: 输出尺寸
        use_color: 是否使用颜色
    
    返回:
        字符串行列表
    """
    lines = []
    
    for row in range(height):
        line = ""
        for col in range(width):
            if sierpinski(col, row):
                if use_color:
                    line += Colors.CYAN + "█" + Colors.RESET
                else:
                    line += "█"
            else:
                line += " "
        lines.append(line)
    
    return lines


def save_to_file(lines: List[str], filename: str) -> None:
    """
    将渲染结果保存到文本文件
    
    参数:
        lines: 字符串行列表
        filename: 输出文件名
    """
    with open(filename, 'w', encoding='utf-8') as f:
        for line in lines:
            # 移除 ANSI 颜色代码
            clean_line = line
            for attr in dir(Colors):
                if attr.startswith('_'):
                    continue
                value = getattr(Colors, attr)
                if isinstance(value, str) and value.startswith('\033'):
                    clean_line = clean_line.replace(value, '')
            f.write(clean_line + '\n')


def get_terminal_size() -> Tuple[int, int]:
    """
    获取终端尺寸
    
    返回:
        (宽度, 高度) 元组
    """
    try:
        columns, rows = os.get_terminal_size()
        return columns, rows - 2  # 留出一些空间给提示信息
    except:
        return 80, 24


def print_banner() -> None:
    """打印程序横幅"""
    banner = f"""
{Colors.BRIGHT_CYAN}{Colors.BOLD}
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║   🎨 分形终端艺术生成器 (Fractal Terminal Art Generator)      ║
║                                                               ║
║   在终端中生成美丽的分形图案                                   ║
║   使用 ASCII/Unicode 字符和 ANSI 颜色                         ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
{Colors.RESET}"""
    print(banner)


def print_examples() -> None:
    """打印使用示例"""
    examples = f"""
{Colors.BRIGHT_YELLOW}使用示例:{Colors.RESET}

  {Colors.GREEN}# 生成曼德博集合（默认）{Colors.RESET}
  python fractal_art.py

  {Colors.GREEN}# 生成朱利亚集合{Colors.RESET}
  python fractal_art.py --type julia --c-real -0.7 --c-imag 0.27015

  {Colors.GREEN}# 生成燃烧船分形{Colors.RESET}
  python fractal_art.py --type burning-ship

  {Colors.GREEN}# 生成谢尔宾斯基三角形{Colors.RESET}
  python fractal_art.py --type sierpinski

  {Colors.GREEN}# 使用火焰配色方案{Colors.RESET}
  python fractal_art.py --color-scheme fire

  {Colors.GREEN}# 放大查看细节{Colors.RESET}
  python fractal_art.py --zoom 10 --center-x -0.7435669 --center-y 0.1314023

  {Colors.GREEN}# 保存到文件{Colors.RESET}
  python fractal_art.py --output mandelbrot.txt

  {Colors.GREEN}# 禁用颜色（适合保存到文件）{Colors.RESET}
  python fractal_art.py --no-color --output fractal.txt

  {Colors.GREEN}# 使用详细字符集{Colors.RESET}
  python fractal_art.py --charset detailed --max-iter 200
"""
    print(examples)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="分形终端艺术生成器 - 在终端中生成美丽的分形图案",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python fractal_art.py                              # 默认曼德博集合
  python fractal_art.py --type julia                 # 朱利亚集合
  python fractal_art.py --type burning-ship          # 燃烧船分形
  python fractal_art.py --type sierpinski            # 谢尔宾斯基三角形
  python fractal_art.py --zoom 10 --center-x -0.74  # 放大查看
  python fractal_art.py --output fractal.txt         # 保存到文件
        """
    )
    
    parser.add_argument(
        "--type", "-t",
        choices=["mandelbrot", "julia", "burning-ship", "sierpinski"],
        default="mandelbrot",
        help="分形类型 (默认: mandelbrot)"
    )
    
    parser.add_argument(
        "--width", "-W",
        type=int,
        default=None,
        help="输出宽度（字符数，默认: 自动检测终端宽度）"
    )
    
    parser.add_argument(
        "--height", "-H",
        type=int,
        default=None,
        help="输出高度（行数，默认: 自动检测终端高度）"
    )
    
    parser.add_argument(
        "--max-iter", "-i",
        type=int,
        default=100,
        help="最大迭代次数 (默认: 100)"
    )
    
    parser.add_argument(
        "--zoom", "-z",
        type=float,
        default=1.0,
        help="缩放级别 (默认: 1.0)"
    )
    
    parser.add_argument(
        "--center-x",
        type=float,
        default=None,
        help="中心点 X 坐标"
    )
    
    parser.add_argument(
        "--center-y",
        type=float,
        default=None,
        help="中心点 Y 坐标"
    )
    
    parser.add_argument(
        "--c-real",
        type=float,
        default=-0.7,
        help="朱利亚常数实部 (默认: -0.7)"
    )
    
    parser.add_argument(
        "--c-imag",
        type=float,
        default=0.27015,
        help="朱利亚常数虚部 (默认: 0.27015)"
    )
    
    parser.add_argument(
        "--color-scheme", "-c",
        choices=["rainbow", "fire", "ice", "mono"],
        default="rainbow",
        help="颜色方案 (默认: rainbow)"
    )
    
    parser.add_argument(
        "--charset",
        choices=["standard", "detailed", "blocks"],
        default="standard",
        help="字符集 (默认: standard)"
    )
    
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="禁用颜色输出"
    )
    
    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="输出文件路径"
    )
    
    parser.add_argument(
        "--examples",
        action="store_true",
        help="显示使用示例"
    )
    
    parser.add_argument(
        "--list-presets",
        action="store_true",
        help="列出预设的有趣坐标"
    )
    
    args = parser.parse_args()
    
    # 显示示例
    if args.examples:
        print_banner()
        print_examples()
        return
    
    # 显示预设
    if args.list_presets:
        print_banner()
        print(f"\n{Colors.BRIGHT_YELLOW}有趣的坐标预设:{Colors.RESET}\n")
        presets = [
            ("曼德博集合 - 海马谷", -0.7435669, 0.1314023, 200),
            ("曼德博集合 - 螺旋", -0.7463, 0.1102, 500),
            ("曼德博集合 - 闪电", -0.1011, 0.9563, 100),
            ("朱利亚集合 - 经典", -0.7, 0.27015, 100),
            ("朱利亚集合 - 树枝", -0.8, 0.156, 100),
            ("朱利亚集合 - 闪电", -0.4, 0.6, 100),
            ("燃烧船 - 全貌", -0.4, -0.6, 1.0),
            ("燃烧船 - 细节", -1.75, -0.03, 50),
        ]
        for name, cx, cy, zoom in presets:
            print(f"  {Colors.CYAN}{name}{Colors.RESET}")
            print(f"    中心: ({cx}, {cy})  缩放: {zoom}")
            print()
        return
    
    # 获取终端尺寸
    term_width, term_height = get_terminal_size()
    width = args.width or term_width
    height = args.height or term_height
    
    # 限制最大尺寸
    width = min(width, 200)
    height = min(height, 100)
    
    # 设置默认中心点
    if args.center_x is None:
        if args.type == "mandelbrot":
            center_x = -0.5
        elif args.type == "burning-ship":
            center_x = -0.4
        else:
            center_x = 0.0
    else:
        center_x = args.center_x
    
    if args.center_y is None:
        if args.type == "mandelbrot":
            center_y = 0.0
        elif args.type == "burning-ship":
            center_y = -0.6
        else:
            center_y = 0.0
    else:
        center_y = args.center_y
    
    # 是否使用颜色
    use_color = not args.no_color and args.output is None
    
    # 打印信息
    if not args.output:
        print_banner()
        print(f"\n{Colors.BRIGHT_YELLOW}分形类型:{Colors.RESET} {args.type}")
        print(f"{Colors.BRIGHT_YELLOW}尺寸:{Colors.RESET} {width} × {height}")
        print(f"{Colors.BRIGHT_YELLOW}最大迭代:{Colors.RESET} {args.max_iter}")
        print(f"{Colors.BRIGHT_YELLOW}缩放:{Colors.RESET} {args.zoom}x")
        print(f"{Colors.BRIGHT_YELLOW}中心:{Colors.RESET} ({center_x}, {center_y})")
        print(f"{Colors.BRIGHT_YELLOW}颜色方案:{Colors.RESET} {args.color_scheme}")
        print()
    
    # 渲染分形
    if args.type == "mandelbrot":
        lines = render_mandelbrot(
            width, height, center_x, center_y, args.zoom,
            args.max_iter, args.color_scheme, args.charset, use_color
        )
    elif args.type == "julia":
        lines = render_julia(
            width, height, args.c_real, args.c_imag, args.zoom,
            args.max_iter, args.color_scheme, args.charset, use_color
        )
    elif args.type == "burning-ship":
        lines = render_burning_ship(
            width, height, center_x, center_y, args.zoom,
            args.max_iter, args.color_scheme, args.charset, use_color
        )
    elif args.type == "sierpinski":
        lines = render_sierpinski(width, height, use_color)
    else:
        print(f"错误: 未知的分形类型 '{args.type}'")
        sys.exit(1)
    
    # 输出结果
    if args.output:
        save_to_file(lines, args.output)
        print(f"{Colors.GREEN}✓ 已保存到文件: {args.output}{Colors.RESET}")
    else:
        for line in lines:
            print(line)
        print(f"\n{Colors.BRIGHT_BLACK}提示: 使用 --output 保存到文件，使用 --examples 查看示例{Colors.RESET}")


if __name__ == "__main__":
    main()
