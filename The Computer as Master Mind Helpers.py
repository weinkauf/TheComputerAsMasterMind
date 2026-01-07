####################### Working with Indices #######################

#~ There are 15 possible answers given 4 black/white pins.
#~ While it is not possible to have 3 black pins and 1 white pin as an answer (denoted as b3w1),
#~ the case is included anyway for reasons of symmetry, beauty, and alignment with Knuth's paper.
#~ Number of Pins:  4    3    2    1    0
#~                 b0w4 b0w3 b0w2 b0w1 b0w0
#~                 b1w3 b1w2 b1w1 b1w0
#~                 b2w2 b2w1 b2w0
#~                 b3w1 b3w0
#~                 b4w0
#~
#~ Index: 0    1    2    3    4    5    6    7    8    9    10   11   12   13   14
#~       b0w4 b0w3 b0w2 b0w1 b0w0 b1w3 b1w2 b1w1 b1w0 b2w2 b2w1 b2w0 b3w1 b3w0 b4w0

IndexLookup = \
[
    [ 4,  3,  2,  1,  0],
    [ 8,  7,  6,  5],
    [11, 10,  9],
    [13, 12],
    [14]
]

ReverseIndexLookup = \
[
    (0,4), (0,3), (0,2), (0,1), (0,0),
    (1,3), (1,2), (1,1), (1,0),
    (2,2), (2,1), (2,0),
    (3,1), (3,0),
    (4,0)
]

def GetLinearIndex(Black, White):
    return IndexLookup[Black][White]    

def RecoverBW(LinearIndex):
    return ReverseIndexLookup[LinearIndex]

def GetBWString(Black, White):
    return f"b{Black}w{White}"

def GetBWStringLinear(LinearIndex):
    Black, White = RecoverBW(LinearIndex)
    return GetBWString(Black, White)
