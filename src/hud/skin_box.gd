class_name SkinBox
extends StyleBox
## A frame from the screens' sheet as a style box (`UiSkin.box`).

var piece: String = "frame/panel"
var tint: Color = Color.WHITE


func _draw(to: RID, rect: Rect2) -> void:
	UiSkin.frame(to, piece, rect, tint)
