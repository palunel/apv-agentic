def fmt(value: int | float | str, unit: str = '', dec: int = 0) -> str:
    precision = {0: '.0f', 1: '.1f', 2: '.2f', 3: '.3f'}

    formatted = (
        f'{value:,{precision[dec]}}'
        if isinstance(value, (int, float)) else
        str(value)
    )


    return f'{formatted} {unit}' if unit else f'{formatted}'
