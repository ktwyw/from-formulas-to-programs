' Darcy friction factor, usable in a cell as =FRICTION(B2, C2)
' Valid for Re > 0 (returns 0 at zero flow); linearly interpolates the transitional band 2300..4000.
Function FRICTION(Re As Double, relRough As Double) As Double
    Dim fLam As Double, fTurb As Double, w As Double
    If Re <= 0 Then
        FRICTION = 0
    ElseIf Re < 2300 Then
        FRICTION = 64 / Re
    ElseIf Re < 4000 Then
        fLam = 64 / 2300
        fTurb = 0.25 / (Log(relRough / 3.7 + 5.74 / 4000 ^ 0.9) / Log(10)) ^ 2
        w = (Re - 2300) / (4000 - 2300)
        FRICTION = (1 - w) * fLam + w * fTurb
    Else
        FRICTION = 0.25 / (Log(relRough / 3.7 + 5.74 / Re ^ 0.9) / Log(10)) ^ 2
    End If
End Function

' A macro that fills a table with the Euler solution of the drag problem
Sub DragTable()
    Dim m As Double, c As Double, g As Double, dt As Double, v As Double
    Dim n As Integer
    m = 80: c = 0.25: g = 9.81: dt = 0.5: v = 0
    Range("A1:B1").Value = Array("t (s)", "v (m/s)")
    For n = 0 To 40
        Cells(n + 2, 1).Value = n * dt
        Cells(n + 2, 2).Value = v
        v = v + dt * (g - c / m * v ^ 2)
    Next n
End Sub
