def line_num(
        width: int,
        line_number: int,
        is_soft_wrap: int,
    ) -> str:
    return f"{line_number+1:>{width}} |"