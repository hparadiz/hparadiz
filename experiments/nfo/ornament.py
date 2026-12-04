"""Original CP437 lettering and ornament. The strings are the drawing."""

def draw_art(width=79, height=77):
    g = [[' ']*width for _ in range(height)]
    def put(x,y,s):
        for i,ch in enumerate(s):
            if ch!=' ' and 0<=x+i<width and 0<=y<height:g[y][x+i]=ch
    def stamp(x,y,rows):
        for j,s in enumerate(rows):put(x,y+j,s)
    flips=str.maketrans('▌▐/\\()<>','▐▌\\/)(><')
    def reflect(s):return s.translate(flips)[::-1]

    # Narrow engraved hooks open into a broad, nested crown.
    crown=[
        '                   ▄',
        '        ▄▄▄     ▄▄██▀',
        '    ▄▄█▀▀ ▀█▄ ▄█▓▀   ▄',
        '  ▄█▀ ▄▄▓▄ ▐█▐█▒  ▄█▀',
        ' ▐█▌▄█▀ ▀█▄█▀██░ ▐█▌',
        '  ▀██▌ ░ ▐██▄ ▀█▄ ▀█▄▄',
        ' ▄▄ ▀█▄▄▄█▀▓██▄ ▀█▄▄ ▀█▄',
        '▐▓█▌ ▀▀▀▀ ▄█▀▀██▄ ▀▓█▄ ▐█',
        ' ▀▀ ▄▄▄▄██▀ ▄ ▀▓██▄ ▐█▌▐▓',
        '  ▄█▀▀▀▀ ▄▄█▀ ▄ ▀██▌ █▀ ▀',
    ]
    stamp(1,1,crown)
    for y,s in enumerate(crown):put(width-2-len(s),1+y,reflect(s))
    stamp(31,0,[
        '       ▄       ',
        '      ▐█▌      ',
        '   ▄▄ ▐▓▌ ▄▄   ',
        '  ▀▓██▄█▄██▓▀  ',
        '    ▀█▓▓▓█▀    ',
        ' ▄▄▄█▀░▀░▀█▄▄▄ ',
        '▐█▀░ ▄▓█▓▄ ░▀█▌',
        ' ▀▄▄█▀ ▀ ▀█▄▄▀ ',
    ])

    # Each letter has a cut face, shaded stem, and distinct terminals.
    letters={
      'H':[
        '▄▄▄  ▄▄▄','▐██▌ ▐█▌','▐██▌ ▐█▌','▐███▄▄█▌','▐██▓▀▀█▌',
        '▐██▒ ▐█▌','▐██░ ▐█▌','▐██▄ ▐█▄',' ▀▀▀  ▀▀'],
      'P':[
        ' ▄▄▄▄▄  ','▐██▀▀██▄','▐██▌ ▐█▓','▐███▄██▀','▐██▓▀▀  ',
        '▐██▒    ','▐██░    ','▐██▄    ',' ▀▀▀    '],
      'A':[
        '  ▄▄▄▄  ',' ▄██▀██▄',' ██▌ ▐█▓',' ██▌ ▐█▓',' ███▄▄█▓',
        ' ██▓▀▀█▓',' ██▒ ▐█▓','▄██░ ▐█▄','▀▀▀▀  ▀▀'],
      'R':[
        ' ▄▄▄▄▄  ','▐██▀▀██▄','▐██▌ ▐█▓','▐███▄██▀','▐██▓▀██▄',
        '▐██▒ ▐█▓','▐██░ ▐█▓','▐██▄ ▐██',' ▀▀▀  ▀▀'],
      'D':[
        ' ▄▄▄▄▄  ','▐██▀▀██▄','▐██▌ ▐█▓','▐██▌ ▐█▓','▐██▓ ▐█▓',
        '▐██▒ ▐█▓','▐██░ ▐█▓','▐██▄▄██▀',' ▀▀▀▀▀  '],
      'I':[
        '▄▄▄▄▄','▀███▀',' ▐█▌ ',' ▐█▌ ',' ▐█▓ ',
        ' ▐█▒ ',' ▐█░ ','▄███▄','▀▀▀▀▀'],
      'Z':[
        '▄▄▄▄▄▄▄▄','▀▀▀▀▄██▓','   ▄██▀ ','  ▄██▀  ',' ▄██▓   ',
        '▐██▒    ','███░    ','███▄▄▄▄▄','▀▀▀▀▀▀▀▀'],
    }
    logo=[''.join(letters[c][y]+' ' for c in 'HPARADIZ').rstrip() for y in range(9)]
    lx=(width-max(map(len,logo)))//2
    # Erase the crown only where the solid wordmark needs breathing room.
    for y in range(10,20):
        for x in range(lx-1,width-lx+1):g[y][x]=' '
    for y,line in enumerate(logo):
        for x,ch in enumerate(line):
            if ch!=' ' and g[11+y][lx+x+1]==' ':g[11+y][lx+x+1]='░'
    stamp(lx,10,logo)
    put(4,20,'▀▄▄ ▀▀▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▀▀ ▄▄▀')
    put(5,21,' ▀▀▓▄▄▄▄ ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀ ▄▄▄▄▓▀▀')

    # Side carving. Paired contour lines, hollow loops, feathered cuts and
    # little broken terminals retain detail at the actual character resolution.
    rail=[
      ' ▄▄▓▓▄▄',
      '▐█▀░▒▀█▄',
      ' ▀█▄ ░▐▓▌',
      '  ▐█▓ ▐█▌',
      ' ▄█▀ ▄██▀',
      '▐█▌▄█▀▀',
      '▐▓██▌ ░▄',
      ' ▀█▓▄ ▐█▌',
      '▄  ▀██▄█▀',
      '▐█▄ ▐█▓',
      ' ▀██▄█▌',
      '   ▀██▌ ▄',
      ' ▄█ ▐█▒▐▓▌',
      '▐█▌ ▐█░ ▀',
      '▐▓▌ ▐█▌',
      ' ▀█▄█▓',
      ' ░▐██▌ ▄',
      ' ▄█▀ ▄█▌',
      '▐█▒▄██▀',
      ' ▀██▀ ▄▄',
      '▄ ▐▓▌▐█▌',
      '▐█▄▀█▄█▀',
      ' ▀██▄▓▌',
      ' ▄ ▀██▌',
      '▐▓▌ ▐█▒',
      ' ▀  ▐█░ ▄',
      ' ▄█▄█▓ ▐█',
      '▐█▀▀██▄█▀',
      '▐▓░ ▐█▓',
      ' ▀█▄▄█▌',
      ' ▄ ▀▀██▄',
      '▐█▌ ▄██▀',
      ' ▀█▄█▀ ▄',
      '▄ ▐█▒ ▐█▌',
      '▐█▄█░  ▀',
      ' ▀██▄ ▄▄',
      ' ░ ▀█▄██▌',
      '  ▄ ▐█▓█▀',
      ' ▐█▄█▀░',
      '  ▀▀ ▄▓▄',
    ]
    stamp(0,23,rail)
    for y,s in enumerate(rail):
        right=reflect(s)
        if y in (7,17,30):right=right.replace('░','▒').replace('▄','▀',1)
        put(width-len(right),23+y,right)

    # Interwoven lower cartouche. Thin incisions split the broad ribbons.
    foot=[
      '       ▄▄▄▄       ▄▄                       ▄▄       ▄▄▄▄',
      '   ▄▄█▀▀░▀██▄  ▄█▀▀█▄     ▄▄▄▄▄▄▄     ▄█▀▀█▄  ▄██▀░▀▀█▄▄',
      ' ▄█▀ ▄▄▄▄ ▐█▓▐█▌ ░▐▓▌ ▄█▀▀░▒░▀▀█▄ ▐▓▌░ ▐█▌▐▓█▌ ▄▄▄▄ ▀█▄',
      '▐█▌▄█▀░▀█▄█▀  ▀█▄▄█▀ ▄█▀ ▄▄▄▄▄ ▀█▄ ▀█▄▄█▀  ▀█▄█▀░▀█▄▐█▌',
      ' ▀██▌░ ░██▀ ▄▄ ▀▀ ▄▄█▀ ▄█▀░▒░▀█▄ ▀█▄▄ ▀▀ ▄▄ ▀██░ ░▐██▀',
      '▄ ▀▀█▄▄█▀ ▄█▀▀██▄▄█▀ ▄█▀ ▄▓█▓▄ ▀█▄ ▀█▄▄██▀▀█▄ ▀█▄▄█▀▀ ▄',
      '▐█▄▄ ▀▀ ▄█▀ ░ ▐█▓▀ ▄█▀ ▄█▀▀▀▀▀█▄ ▀█▄ ▀▓█▌ ░ ▀█▄ ▀▀ ▄▄█▌',
      ' ▀▀██▄▄█▀ ▄█▄ ▐█▒ ▐█▌ ▐▓▌ ▄▄ ▐▓▌ ▐█▌ ▒█▌ ▄█▄ ▀█▄▄██▀▀',
      '    ▀▀▀ ▄█▀░▀█▄█░  ▀█▄ ▀█▄██▄█▀ ▄█▀  ░█▄█▀░▀█▄ ▀▀▀',
      '       ▐▓▌   ▐██▄   ▀▀█▄▄▀██▀▄▄█▀▀   ▄██▌   ▐▓▌',
      '        ▀█▄▄▄█▀▀▀██▄▄▄ ▀▀█▓▓█▀▀ ▄▄▄██▀▀▀█▄▄▄█▀',
      '          ▀▀▀      ▀▀▀██▄▄▀▀▄▄██▀▀▀      ▀▀▀',
      '                        ▀▓██▓▀',
    ]
    for y,s in enumerate(foot):put((width-len(s))//2,63+y,s)
    return g
