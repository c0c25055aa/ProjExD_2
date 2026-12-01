import os
import random
import sys
import time
import pygame as pg

WIDTH, HEIGHT = 1100, 650
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 練習1
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0),
}


def check_bound(rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんrect or 爆弾rect
    戻り値：tuple(横座標判定, 縦座標判定)
    補足：画面内ならTrue、画面外ならFalse
    """
    x, y = True, True
    if rct.left < 0 or WIDTH < rct.right:  # 横座標のはみ出し判定
        x = False
    if rct.top < 0 or HEIGHT < rct.bottom:  # 縦座標のはみ出し判定
        y = False
    return x, y


# 演習2
def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    引数：なし
    戻り値：tuple(爆弾サーフェースのリスト, 加速度のリスト)
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]  # Issue-1を修正
    return bb_imgs, bb_accs  # Issue-1を修正


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    引数：なし
    戻り値：dict{}
    """
    kk_img = pg.image.load("fig/3.png")
    kk_dict = {
        (0, 0): pg.transform.rotozoom(kk_img, 0, 0.9),
        (+5, 0): pg.transform.rotozoom(pg.transform.flip(kk_img, True, False), 0, 0.9),
        (+5, -5): pg.transform.rotozoom(
            pg.transform.flip(kk_img, True, False), 45, 0.9
        ),
        (0, -5): pg.transform.rotozoom(pg.transform.flip(kk_img, True, False), 90, 0.9),
        (-5, -5): pg.transform.rotozoom(kk_img, 315, 0.9),
        (-5, 0): pg.transform.rotozoom(kk_img, 0, 0.9),
        (-5, +5): pg.transform.rotozoom(kk_img, 45, 0.9),
        (0, +5): pg.transform.rotozoom(
            pg.transform.flip(kk_img, True, False), 270, 0.9
        ),
        (+5, +5): pg.transform.rotozoom(
            pg.transform.flip(kk_img, True, False), 315, 0.9
        ),
    }
    return kk_dict


# 演習4
def calc_orientation(
    org: pg.Rect, dst: pg.Rect, current_xy: tuple[float, float]
) -> tuple[float, float]:
    """
    引数：org(爆弾rect), dst(こうかとんrect), current_xy(現在の速度)
    戻り値：tuple(爆弾の速度)
    補足：爆弾はこうかとんに向かって移動する
    """
    dx = dst.centerx - org.centerx
    dy = dst.centery - org.centery
    dist = (dx**2 + dy**2) ** 0.5

    if dist < 300:
        return current_xy

    speed = (current_xy[0] ** 2 + current_xy[1] ** 2) ** 0.5
    vx = dx / dist * speed
    vy = dy / dist * speed
    return vx, vy


# 演習1
def gameover(screen: pg.Surface) -> None:
    """
    引数：mainのscreen
    戻り値：なし
    """
    # 背景の設定
    bg_img = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(bg_img, (0, 0, 0), pg.Rect(0, 0, WIDTH, HEIGHT))
    bg_img.set_alpha(200)

    # テキストの設定
    font = pg.font.Font(None, 80)
    txt = font.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect()
    txt_rct.center = int(WIDTH / 2), int(HEIGHT / 2)
    bg_img.blit(txt, txt_rct)

    # こうかとんの設定
    kk_img = pg.image.load("fig/8.png")
    kk_left_rect = kk_img.get_rect()
    kk_left_rect.center = int(WIDTH / 2 - 200), int(HEIGHT / 2)
    kk_right_rect = kk_img.get_rect()
    kk_right_rect.center = int(WIDTH / 2 + 200), int(HEIGHT / 2)
    bg_img.blit(kk_img, kk_left_rect)
    bg_img.blit(kk_img, kk_right_rect)

    screen.blit(bg_img, [0, 0])
    pg.display.update()
    time.sleep(5)


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_img = pg.Surface((20, 20))  # 練習2(からのサーフェースを作成)
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)  # 練習2(赤い円を描画)
    bb_img.set_colorkey((0, 0, 0))  # 練習2(サーフェースの黒い部分を透明)
    bb_rct = bb_img.get_rect()
    bb_rct.centerx = random.randint(0, WIDTH)  # 練習2(爆弾の初期x座標)
    bb_rct.centery = random.randint(0, HEIGHT)  # 練習2(爆弾の初期y座標)
    clock = pg.time.Clock()
    # 練習2
    vx = +5
    vy = +5
    tmr = 0
    # 演習2
    bb_imgs, bb_accs = init_bb_imgs()
    # 演習3
    kk_imgs = get_kk_imgs()

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return

        # 練習4
        if kk_rct.colliderect(bb_rct):
            print("ゲームオーバー")
            return gameover(screen)

        screen.blit(bg_img, [0, 0])

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, value in DELTA.items():  # 練習1
            if key_lst[key]:
                sum_mv[0] += value[0]
                sum_mv[1] += value[1]
        kk_rct.move_ip(sum_mv)
        # 練習3
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])
        # 演習3
        kk_img = kk_imgs[sum_mv[0], sum_mv[1]]

        # 演習2
        bb_img = bb_imgs[min(tmr // 500, 9)]  # 演習4
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height

        # 演習4
        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))

        # 演習2
        avx = vx * bb_accs[min(tmr // 500, 9)]
        avy = vy * bb_accs[min(tmr // 500, 9)]

        # 練習3
        bb_rct.move_ip(avx, avy)
        x, y = check_bound(bb_rct)
        if not x:
            vx *= -1
        if not y:
            vy *= -1

        screen.blit(kk_img, kk_rct)
        screen.blit(bb_img, bb_rct)  # 練習2
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
