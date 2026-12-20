"""Pantry's data model."""
from dataclasses import dataclass


@dataclass
class Recipe:
    id: int
    title: str
    servings: int


@dataclass
class Ingredient:
    id: int
    recipe_id: int
    name: str
    grams: int
