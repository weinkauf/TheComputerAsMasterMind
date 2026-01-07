from itertools import permutations, product
import sys
from timeit import default_timer as timer

#~ pip install anytree
from anytree import AnyNode, Node, RenderTree, AsciiStyle
from anytree.exporter import JsonExporter
from anytree.search import findall

#~ The types of Pins that our Mastermind game is using.
#~ Careful, other parts of the code are hard-coded to the number of items.
Colors = ["A", "B", "C", "D", "E", "F"]

#~ Some helpers regarding the indexing. Read it to understand the indexing in this code.
filename = "The Computer as Master Mind Helpers.py" 
with open(filename, "rb") as source_file:
    code = compile(source_file.read(), filename, "exec")
exec(code)


def Evaluation(Test, Code):
    #~ Definition: Test and Code are strings of equal length: x_i and y_i
    n = len(Test)
    
    #~ Rule 1: A black hit is given when Test and Code coincide for a position, i.e., x_i == y_i
    TestUsedIndices = []
    Black = 0
    for i in range(n):
        if (Test[i] == Code[i]):
            Black += 1
            TestUsedIndices.append(i)
    
    #~ Rule 2: A white hit is given if Test and Code have a matching letter at different positions.
    #~ Details: x_i == y_j for i != j, and either position has not been used in another hit.
    White = 0
    CodeUsedIndices = TestUsedIndices.copy() #Bruh!
    for i in range(n):
        if (i in TestUsedIndices): continue
        for j in range(n):
            if (i == j): continue
            if (j in CodeUsedIndices): continue
            if (Test[i] == Code[j]):
                White += 1
                CodeUsedIndices.append(j)
                #~ TestUsedIndices.append(i) #not needed because of the outer loop and since we break now
                break
    
    return (Black, White)


def Evaluation2(Test, Code):
    #~ Definition: Test and Code are _lists_ of equal length: x_i and y_i
    n = len(Test)
    
    #~ Rule 1: A black hit is given when Test and Code coincide for a position, i.e., x_i == y_i
    #~ A position is only used once, so we delete it here in preparation also for the white evaluation below.
    Black = 0
    for i in range(n-1, -1, -1):
        if (Test[i] == Code[i]):
            Black += 1
            del Test[i]
            del Code[i]
    
    #~ Rule 2: A white hit is given if Test and Code have a matching letter at different positions.
    #~ Details: x_i == y_j for i != j, and either position has not been used in another hit.
    #~ This is identical to the following:
    #~ Consider n_k and n_l the number of times that a color appears in the code and test. The number of white hits equals min(n_k, n_l) for that color, if we removed the black hits as we do above.
    White = 0
    for C in Colors:
        White += min(Test.count(C), Code.count(C))

    return (Black, White)


def Evaluation3(Test, Code):
    n = len(Test)
    Black = 0
    for i in range(n-1, -1, -1):
        if (Test[i] == Code[i]):
            Black += 1
            Test[i] = 'X'
            Code[i] = 'X'
    
    White = 0
    for C in Colors:
        White += min(Test.count(C), Code.count(C))

    return (Black, White)

#~ The performance of the EvaluationX() functions is similar, if they get their proper input types.
#~ But Evaluation2/3() require list inputs and the often used product() returns tuples, so the required type conversion incurs a performance penalty.
#~ On the other hand, Evaluation() works just fine and fast with tuples.
def EvaluationPerformance():
    start = timer()
    for _ in range(1000000):
        Evaluation("ABAC", "CBCA")
        #~ Evaluation(["A", "B", "A", "C"], ["C", "B", "C", "A"])
    end = timer()
    print(f"Classic: {end-start} seconds.")

    start = timer()
    for _ in range(1000000):
        Evaluation2(["A", "B", "A", "C"], ["C", "B", "C", "A"])
    end = timer()
    print(f"New: {end-start} seconds.")

    start = timer()
    for _ in range(1000000):
        Evaluation3(["A", "B", "A", "C"], ["C", "B", "C", "A"])
    end = timer()
    print(f"Newest: {end-start} seconds.")


####################### Optimization #######################

def FindMinMaxSolution(AllTestPatterns, AvailableCodes):
    SmallestMaxValue = 10101010101101
    SmallestMaxTest = "XXXX"
    SmallestAnswers = [0 for i in range(15)]
    SmallestCodesPerAnswer = [list() for i in range(15)]
    bValidSolution = False

    for Test in AllTestPatterns:
        #~ Given this test and all possible codes, check which answers would be given how often.
        Answers = [0 for i in range(15)]
        CodesPerAnswer = [list() for i in range(15)]
        for Code in AvailableCodes:
            Black, White = Evaluation(Test, Code)
            Answers[GetLinearIndex(Black, White)] += 1
            CodesPerAnswer[GetLinearIndex(Black, White)].append(Code)

        #~ Save the test pattern where the largest answer group is smallest (minimizing the maximum).
        #~ Out of those test patterns, we prefer the ones with a valid answer (see Knuth's paper as well).
        #~ Out of those, we take the lexicographically first one.
        ThisMax = max(Answers)
        if ((ThisMax < SmallestMaxValue) or (ThisMax == SmallestMaxValue and not bValidSolution and Answers[14] > 0)):
            bValidSolution = (Answers[14] > 0)
            SmallestMaxTest = Test
            SmallestMaxValue = ThisMax
            SmallestAnswers = Answers.copy()
            SmallestCodesPerAnswer = CodesPerAnswer.copy()
    
    return SmallestMaxTest, SmallestCodesPerAnswer


################### Main ###################
#~ EvaluationPerformance()

#~ Which version do we consider?
#~ This is the classic version including repeats; 1296 total number of codes.
AllTestPatterns = list(product(Colors, repeat=4))
AllCodes = list(product(Colors, repeat=4))

#~ This version does not allow repeats for the code; 360 total number of codes.
#~ But the code breaker is allowed to use repeats.
#~ AllTestPatterns = list(product(Colors, repeat=4))
#~ AllCodes = list(permutations(Colors, 4)) #no repeats allowed; 360 total number of codes


#~ Create a root and push it into the queue
Queue = []
Root = Node("XXXX", Pattern = "XXXX", Codes = AllCodes, AnswerIdx = -1)
Queue.append(Root)

while len(Queue) > 0:
    Parent = Queue.pop(0)
    
    #~ Identify the best test pattern for this part of the solution tree
    TestPattern, CodesPerAnswer = FindMinMaxSolution(AllTestPatterns, Parent.Codes)
    #~ Save the test pattern
    Parent.Pattern = "".join(TestPattern)
    Parent.name = Parent.Pattern

    #~ Create new children for this parent
    for Index, CodesOfChild in enumerate(CodesPerAnswer):
        NewChild = Node("XXXX", Pattern = "XXXX", Codes = CodesOfChild, AnswerIdx = Index, parent=Parent)
        if len(CodesOfChild) > 1:
            Queue.append(NewChild)
        else:
            CodesAsStrings = ["".join(t) for t in CodesOfChild]
            NewChild.Pattern = " or ".join(CodesAsStrings)
            NewChild.name = NewChild.Pattern

print(Root.height)
print(len(Root.leaves))
#~ print(RenderTree(Root, style=AsciiStyle()))

#~ res = findall(Root, filter_=lambda node: node.Pattern == Root.Pattern)
#~ print(len(res))
#~ print(res)
#~ sys.exit(0)

#~ Export it to file
Exp = JsonExporter()
with open("ClassicMastermindTree.json", "w") as f:
#~ with open("FamilyMastermindTree.json", "w") as f:
    Exp.write(Root, f)

#~ print(RenderTree(Root, style=AsciiStyle()).by_attr('Pattern'))
#~ print(RenderTree(Root, style=AsciiStyle()))

