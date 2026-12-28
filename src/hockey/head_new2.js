    const hole = (x, y, z) => (z > 0.02 ? Math.pow(Math.abs(x) / 0.1, 2.6) + Math.pow(Math.abs(y - 0.135) / 0.084, 2.6) - 1 : 1),
      shell = wrapRound(slice(sculpted(BODY.mask), hole)[1], Y0, Y1);
    head.add(inked(shell, artMat(0.7, tex)));
